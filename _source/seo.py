"""What Google sees: titles, descriptions, page details, sitemap.xml and robots.txt.
Run from the top folder after changing or adding guides: python3 _source/seo.py"""
import re,glob,html,json,collections,pathlib
B='https://spots.kitingspots.com/';e=html.escape;u=html.unescape
S={'wa':'Western Australia','nt':'Northern Territory','sa':'South Australia','qld':'Queensland','nsw':'New South Wales','vic':'Victoria','tas':'Tasmania'}
NO={'wa/milyering','wa/oyster-stacks'}
P={}
for f in sorted(glob.glob('*/*/index.html')):
    k=f[:-11]
    if k.split('/')[0] not in S:continue
    s=open(f,newline='').read();h=u(re.search('<h1>(.*?)</h1><p>(.*?)</p>',s)[1]);a=u(re.search('<h1>(.*?)</h1><p>(.*?)</p>',s)[2])
    fx={re.sub('<.*?>','',x):u(re.sub('<.*?>','',y)) for x,y in re.findall('<div><dt>(.*?)</dt><dd>(.*?)</dd></div>',s)}
    P[k]=dict(f=f,s=s,n=h,a=a.rsplit(', ',1)[0],x=fx,ll=re.search(r'query=([-\d.]+),([-\d.]+)',s).groups(),v='youtube-nocookie' in s)
C=collections.Counter((k.split('/')[0],p['n']) for k,p in P.items())
def title(k,p):
    st=k.split('/')[0].upper() if k.split('/')[0] in('wa','nt','sa','nsw') else k.split('/')[0].upper() if k.split('/')[0]=='qld' else k.split('/')[0].title()
    st={'QLD':'Qld'}.get(st,st)
    n=p['n']+(', '+p['a'] if C[k.split('/')[0],p['n']]>1 else '')+f', {st}'
    if k in NO:return n+': no kiting here'
    for end in(': wind, tides and map',': wind and map',': wind'):
        t=f'Kitesurfing {n}{end}'
        if len(t)<=60:break
    return t
def skill(v):
    v=v.rstrip('.')
    if re.fullmatch(r'((confident )?(beginner|intermediate|advanced)( to |, )?)+',v.lower()):return v+' level.'
    return v+'.' if v else ''
def desc(k,p):
    pl=p['n']+(f", {p['a']}" if p['a'] and p['a'].lower() not in p['n'].lower() and p['n'].lower() not in p['a'].lower() else '')
    if k in NO:return f'Kiting isn’t allowed at {pl}. See the closest spots where you can kite.'
    low=lambda s:s[0].lower()+s[1:] if s[1:2].islower() else s
    x=p['x'];bits=[f"Kitesurfing guide to {pl}."]
    add=[f"Best wind: {x['Wind'].rstrip('.')}." if x.get('Wind') else '',skill(x.get('Skill','')),f"{x['Water'].rstrip('.')}." if x.get('Water') else '', 'Forecast, photos'+(' and video.' if p['v'] else ' and map.'),f"Ideal tide: {low(x['Ideal tide'].rstrip('.'))}." if x.get('Ideal tide') else '']
    for b in add:
        if b and len(' '.join(bits+[b]))<=158:bits.append(b)
    return ' '.join(bits)
def clean(s): # take out what an earlier run added
    if 'skill-levels/"><meta property="og:description' in s or '<meta property="og:title"' in s and 'ld+json' not in s and 'og:description' in s: s=re.sub(r'<link rel="canonical"[^>]*>(<meta property="og:[^>]*>)+\n','',s,count=1)
    return re.sub(r'<meta property="og:description"[^>]*>.*?</script>\n','',s,count=1)
for k,p in P.items():
    s=clean(p['s']);t,d=e(title(k,p)),e(desc(k,p));st,sl=k.split('/');url=B+k+'/'
    s,a=re.subn('<title>.*?</title>',lambda m:f'<title>{t}</title>',s,count=1)
    s,b=re.subn('(<meta name="description" content=")[^"]*',lambda m:m[1]+d,s,count=1)
    s,c=re.subn('(<meta property="og:title" content=")[^"]*',lambda m:m[1]+t,s,count=1)
    ld={"@context":"https://schema.org","@graph":[{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Australian kite spots","item":B},{"@type":"ListItem","position":2,"name":S[st],"item":B+st+'/'},{"@type":"ListItem","position":3,"name":p['n'],"item":url}]},
      {"@type":"Place","name":p['n'],"url":url,"description":desc(k,p),"image":re.search('og:image" content="([^"]*)',s)[1],"geo":{"@type":"GeoCoordinates","latitude":float(p['ll'][0]),"longitude":float(p['ll'][1])},"address":{"@type":"PostalAddress","addressRegion":S[st],"addressCountry":"AU"}}]}
    x=f'<meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>\n'
    s,g=re.subn('<link rel="stylesheet" href="https://fonts',lambda m:x+m[0],s,count=1)
    assert a==b==c==g==1,k
    open(p['f'],'w',newline='').write(s)
n=collections.Counter(k.split('/')[0] for k in P)
def lst(f,t,d,url):
    s=clean(open(f,newline='').read())
    s=re.sub('<title>.*?</title>',f'<title>{t}</title>',s,count=1);s=re.sub('(<meta name="description" content=")[^"]*',lambda m:m[1]+d,s,count=1)
    s,g=re.subn('<link rel="stylesheet" href="https://fonts',lambda m:f'<link rel="canonical" href="{url}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}">\n'+m[0],s,count=1);assert g==1,f
    open(f,'w',newline='').write(s)
for st in S:
    lst(st+'/index.html',f'Kitesurfing spots in {S[st]}: {n[st]} guides',f'All {n[st]} kitesurfing spots in {S[st]} we’ve mapped, each with the best wind, tide, skill level, hazards, photos and a forecast.',B+st+'/')
lst('index.html',f'Kitesurfing spots in Australia: {len(P)} guides',f'Guides to {len(P)} kitesurfing spots around Australia, state by state: best wind, tides, skill level, hazards, photos and video.',B)
lst('skill-levels/index.html','Kitesurfing skill levels: beginner to advanced','What beginner, intermediate and advanced mean in our kitesurfing spot guides, and which spots suit you.',B+'skill-levels/')
L=['','skill-levels/']+[s+'/' for s in sorted(S)]+[k+'/' for k in sorted(P)]
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{B}{x}</loc></url>\n' for x in L)+'</urlset>\n')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {B}sitemap.xml\n')
