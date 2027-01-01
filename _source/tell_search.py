"""Keeps the page list for Google (sitemap.xml) dated, and tells Bing and friends (IndexNow) which pages changed.
GitHub runs this by itself after every change to the guides: see .github/workflows/search.yml
  python3 _source/tell_search.py dates        update sitemap.xml and list what changed in changed.json
  python3 _source/tell_search.py tell [all]   send the changed pages (or all of them) to IndexNow"""
import sys,re,json,glob,hashlib,pathlib,datetime,time,urllib.request,urllib.error
HOST='spots.kitingspots.com';BASE=f'https://{HOST}/'
ROOT=pathlib.Path(__file__).resolve().parent.parent;STATE=ROOT/'_source/pages.json';MAP=ROOT/'sitemap.xml';CHANGED=ROOT/'changed.json'
def pages():
    out={}
    for f in sorted(glob.glob('**/index.html',root_dir=ROOT,recursive=True)):
        if f.startswith(('_','.')):continue
        s=(ROOT/f).read_text(encoding='utf-8')
        if re.search(r'<meta name="robots"[^>]*noindex',s):continue
        # only what a reader or searcher sees counts as a change, not the header, footer or styling
        seen=re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>|<main>.*?</main>',s,re.S)
        out[f[:-len('index.html')]]=hashlib.sha256(re.sub(r'<svg.*?</svg>|\s+(style|class)="[^"]*"','',''.join(seen),flags=re.S).encode()).hexdigest()[:16]
    return out
def dates():
    old=json.loads(STATE.read_text()) if STATE.exists() else {}
    today=datetime.datetime.now(datetime.timezone.utc).date().isoformat();now=pages()
    if len(now)<100:sys.exit(f'Only {len(now)} pages found, so something is wrong. Nothing changed.')
    new={p:[h,old[p][1] if p in old and old[p][0]==h else today] for p,h in now.items()}
    diff=[p for p in new if new[p]!=old.get(p)]+[p for p in old if p not in new]
    STATE.write_text('{\n'+',\n'.join(f'{json.dumps(p)}:{json.dumps(v)}' for p,v in new.items())+'\n}\n')
    order=sorted(new,key=lambda p:(p.count('/'),p))
    MAP.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{new[p][1]}</lastmod></url>\n' for p in order)+'</urlset>\n',encoding='utf-8')
    CHANGED.write_text(json.dumps(diff));print(len(new),'pages,',len(diff),'changed:',', '.join(diff[:20]) or 'none')
def tell(every):
    L=list(pages()) if every else json.loads(CHANGED.read_text())
    if not L:return print('Nothing to tell.')
    for _ in range(40): # wait until the new pages are really on the site
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{BASE}sitemap.xml?{time.time()}',headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:
                if r.read()==MAP.read_bytes():break
        except OSError as x:print(x)
        time.sleep(15)
    else:sys.exit('The site did not update in time. Run this again with "all" ticked.')
    key=next(f.stem for f in ROOT.glob('*.txt') if re.fullmatch('[0-9a-f]{32}',f.stem))
    body=json.dumps({'host':HOST,'key':key,'keyLocation':f'{BASE}{key}.txt','urlList':[BASE+p for p in L]}).encode()
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow',body,{'Content-Type':'application/json; charset=utf-8','User-Agent':'kitingspots-sitemap/1.0'}),timeout=60) as r:
                return print('Sent',len(L),'pages. Answer:',r.status,r.reason)
        except urllib.error.HTTPError as x:print('Answer:',x.code,x.reason,x.read()[:300])
        except OSError as x:print(x)
        time.sleep(30*(n+1))
    sys.exit('IndexNow did not accept the list.')
if __name__=='__main__':
    dates() if sys.argv[1:2]==['dates'] else tell('all' in sys.argv) if sys.argv[1:2]==['tell'] else sys.exit(__doc__)
