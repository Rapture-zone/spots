"""Open every built page locally; check pictures, links, facts, layout."""
import subprocess,time,glob,sys,json
from playwright.sync_api import sync_playwright as P
s=subprocess.Popen([sys.executable,'-m','http.server','8766','-d','live'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
bad=[];links=set();pages=sorted(glob.glob('live/**/index.html',recursive=True));have={p[4:-10] for p in pages}
try:
  with P() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':375,'height':800});c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort())
    g=c.new_page();g.on('pageerror',lambda e:bad.append(('js',g.url,str(e))))
    for f in pages:
      u=f[4:-10];g.goto('http://127.0.0.1:8766'+u,wait_until='load')
      r=g.evaluate("""()=>({w:document.documentElement.scrollWidth,img:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),l:[...document.querySelectorAll('a[href^="/"]')].map(a=>a.getAttribute('href')),f:document.querySelectorAll('dl div').length,p:document.querySelectorAll('.guide p').length,t:document.title})""")
      if r['w']>375: bad.append(('wide',u,r['w']))
      if r['img']: bad.append(('img',u,r['img']))
      if u.count('/')==3 and 'skill' not in u and (r['f']<5 or r['p']<2): bad.append(('thin',u,r['f'],r['p']))
      for l in r['l']:
        if l not in have and l!='/skill-levels/': bad.append(('link',u,l))
    if len(sys.argv)>1:
      for i,u in enumerate(sys.argv[1:]):
        g.set_viewport_size({'width':1100,'height':900});g.goto('http://127.0.0.1:8766'+u);g.screenshot(path=f'/tmp/c{i}.png',full_page=True)
finally: s.kill()
print(len(pages),'pages, problems:',len(bad));[print(x) for x in bad[:20]]
