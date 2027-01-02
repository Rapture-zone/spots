"""One template + one list of spots = every page. python3 build.py [--live]
Preview mode swaps the YouTube and Windy embeds for stand-ins, because the preview host blocks them."""
import json,sys,html,pathlib,shutil
LIVE='--live' in sys.argv; ROOT='/' if LIVE else ''; e=html.escape
CSS='''*{box-sizing:border-box;min-width:0}
body{margin:0;background:#faebd7;color:#111;color-scheme:light;font:18px/1.6 Jost,"Century Gothic",sans-serif}
.in{max-width:1080px;margin:auto;padding:0 20px}a{color:inherit}
h1,h2{font-weight:600;line-height:1.1;margin:0;text-wrap:balance}h1{font-size:clamp(32px,6vw,50px)}h2{font-size:clamp(24px,4vw,32px)}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:8px 26px;border-radius:30px;background:#000;color:#faebd7;font-weight:600;text-decoration:none}
a:focus-visible{outline:3px solid #ffa75d;outline-offset:3px}
header{background:#012a4a;color:#faebd7}header .in{display:flex;flex-wrap:wrap;gap:4px 26px;align-items:center;padding-block:16px}
header a{text-decoration:none;padding:10px 0}header .logo{margin-right:auto;padding:0}.logo img{display:block;height:120px;width:auto}
@media(max-width:600px){header .logo{width:100%}.logo img{height:96px}}
.top{padding-block:44px;text-align:center}.top p{margin:8px 0 28px;font-size:20px}
dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:0 48px;text-align:left;margin:0 0 32px}
dl div{display:grid;grid-template-columns:120px 1fr;gap:12px;padding:10px 0;border-bottom:1px solid #012a4a33}dt{font-weight:600}dd{margin:0}
.pics{background:#4f6d7a;padding-block:36px}.pics .in{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:20px}
.pics img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px}
.vid{background:#ffa75d;padding-block:44px}.vid .in{max-width:860px}
.frame{display:block;position:relative;aspect-ratio:16/9;border-radius:10px;overflow:hidden;background:#012a4a}
.frame iframe,.frame img{width:100%;height:100%;border:0;object-fit:cover;display:block}
.frame span{position:absolute;inset:auto 0 0;padding:14px 18px;background:#012a4ae6;color:#fff;font-weight:600}
.wind{background:#012a4a;color:#faebd7;padding-block:44px}.wind h2{margin-bottom:18px}
.box{background:#fff;color:#111;border-radius:10px;padding:22px}
.guide{padding-block:48px}.guide .in{max-width:760px}.guide p{margin:18px 0 0}
.near{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 32px;padding:0;list-style:none}.near a{display:block;padding:12px 18px;border:2px solid #012a4a;border-radius:8px;text-decoration:none}
.near{margin-top:18px}h2{text-align:center}.nh{margin-top:44px}.near{justify-content:center}.go{text-align:center}
.wave{overflow:hidden;height:50px;line-height:0;margin:-1px 0;position:relative}
section,footer{position:relative}
.wave svg{width:300%;height:50px;animation:wave-sway 6s ease-in-out infinite alternate}
@keyframes wave-sway{to{transform:translateX(-25%)}}
@media(prefers-reduced-motion:reduce){.wave svg{animation:none}}
.lead{max-width:760px;margin:16px auto 0!important;font-size:19px!important;text-align:left}
.lv{padding-block:44px}.lv .in{max-width:760px}.lv h2{margin-bottom:14px}.lv h3{margin:22px 0 6px;font-size:20px}.lv ul{margin:0;padding-left:22px}.lv li{margin:6px 0}
.b{background:#ffa75d}.i{background:#4f6d7a;color:#fff}.a{background:#012a4a;color:#faebd7}
footer{background:#012a4a;color:#ffa75d;padding:28px 0 36px;font-size:16px}footer a{color:#faebd7}footer strong{font-size:20px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:24px 32px;padding-bottom:28px;border-bottom:1px solid #ffa75d80}
footer nav a{display:block;width:fit-content;padding:5px 0}.fb{display:flex;flex-wrap:wrap;gap:14px 18px;align-content:start;align-items:center}.fb .btn{padding:8px 18px}.ig,.ig img{display:block;width:40px;height:40px;border-radius:50%}@media(max-width:1080px){.fb{grid-column:1/-1;justify-content:center}}@media(max-width:374px){.fb{gap:10px}.fb .btn{padding:8px 12px}}
footer p{margin:18px auto 0;font-size:14px;text-align:center;max-width:860px}
header nav{display:flex;flex-wrap:wrap;gap:4px 26px}header .map{color:#ffa75d}
@media(max-width:700px){header .in{flex-wrap:nowrap;gap:12px;padding-block:10px}header .logo{width:auto}header .logo img{height:84px}
header nav{display:grid;grid-template-columns:auto auto;gap:0 22px}header nav a{display:flex;align-items:center;min-height:27px;padding:0;font-size:16px;line-height:1.2;white-space:nowrap}}'''
# Visitor counter: kitingspots.com pages only, numbers at rapture.goatcounter.com
COUNT=r'''<script>window.goatcounter={no_onload:!/(^|\.)kitingspots\.com$/.test(location.hostname),path:p=>location.hostname.replace(/^www\./,'')+p}</script><script data-goatcounter="https://rapture.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'''
VIEW='''<script>{// Zooming the page (pinch, or browser zoom on a computer) swaps in the originals for photos on screen
const base=devicePixelRatio,vv=window.visualViewport;
const sharpen=()=>{if((vv?vv.scale:1)<1.15&&devicePixelRatio<base*1.15)return;
document.querySelectorAll('.pics img').forEach(b=>{const r=b.getBoundingClientRect();if(b.dataset.done||r.bottom<0||r.top>innerHeight)return;b.dataset.done=1;const n=new Image();n.onload=()=>b.src=n.src;n.onerror=()=>delete b.dataset.done;n.src=b.dataset.full})};
vv?.addEventListener('resize',sharpen);vv?.addEventListener('scroll',sharpen);addEventListener('resize',sharpen);addEventListener('scroll',sharpen,{passive:true})}
{// Directions: iPhone and iPad open Apple Maps, Android opens the default maps app, everything else uses the plain Google Maps link
const ua=navigator.userAgent,ios=/iPad|iPhone|iPod/.test(ua),android=/Android/.test(ua);
document.querySelectorAll('[data-map]').forEach(a=>a.addEventListener('click',ev=>{if(!ios&&!android)return;ev.preventDefault();
const at=a.dataset.map,n=encodeURIComponent(a.dataset.name);
// If no app opens, fall back to Google Maps in the browser
const t=setTimeout(()=>location.href=a.href,2000),stop=()=>clearTimeout(t);
addEventListener('pagehide',stop,{once:true});addEventListener('blur',stop,{once:true});document.addEventListener('visibilitychange',stop,{once:true});
location.href=ios?`maps://?ll=${at}&q=${n}`:`geo:${at}?q=${at}(${n})`}))}</script>'''
SKILL='<a href="https://spots.kitingspots.com/skill-levels/">Skill</a>'
def wave(above,below):
  return f'<div class="wave" style="background:linear-gradient({above} 3px,{below} 3px) 0 0/100% 60px no-repeat" aria-hidden="true"><svg viewBox="0 0 2880 100" preserveAspectRatio="none"><path fill="{above}" d="M0,70 C360,10 1080,100 1440,40 C1800,-60 2520,70 2880,10 L2880,0 L0,0 Z"/></svg></div>'
NAVY,CREAM,SLATE,ORANGE='#012a4a','#faebd7','#4f6d7a','#ffa75d'
def near(s): return '<h2 class="nh">Nearby spots</h2><ul class="near">'+''.join(f'<li><a href="{u}">{e(n)}, {k} km</a></li>' for n,k,u in s['near'])+'</ul>' if s['near'] else '<p></p>'
NOKITE='<p style="background:#012a4a;color:#ffa75d;font-weight:600;font-size:20px;padding:12px 28px;border-radius:12px;width:fit-content;margin:18px auto 26px">No kiting here</p>'  # Milyering, Oyster Stacks
def page(s):
  t=f"{s['name']}, {s['area']}"; at="%s,%s"%tuple(s.get('directions') or (s['lat'],s['lon'])); yt=f"https://www.youtube.com/watch?v={s['video']}"
  alt=lambda i:e(f"{s['name']} from the air, photo {i}")
  vid=(f'<div class="frame"><iframe src="https://www.youtube-nocookie.com/embed/{s["video"]}" title="{e(t)} video" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>' if LIVE else
   f'<a class="frame" href="{yt}"><img src="{s["photos"][0]}" alt=""><span>▶ Watch on YouTube (plays right here on the real site)</span></a>')
  vs=(wave(SLATE,ORANGE)+f'<section class="vid"><div class="in">{vid}</div></section>\n'+wave(ORANGE,NAVY)) if s['video'] else wave(SLATE,NAVY)  # photo-only spots skip the video
  wind=(f'<div class="box"><div data-windywidget="forecast" data-thememode="white" data-tempunit="C" data-windunit="knots" data-lat="{s["lat"]}" data-lng="{s["lon"]}" data-appid="widgets_e5d5d8662b"></div></div><script async src="https://windy.app/widgets-code/forecast/windy_forecast_async.js"></script>' if LIVE else
   '<div class="box">Your live Windy.app forecast sits here on the real site. Previews can’t load it.</div>')
  return f'''<!DOCTYPE html><html lang="en-AU"><head><meta charset="utf-8"><title>{e(s['name'])} kite spot guide</title>
<meta name="claude:search" content="Kite spot guide page for {e(t)}, {e(s['state'])}: quick facts, aerial photos,{' video,' if s['video'] else ''} wind forecast, written guide and nearby spots. A sample of the shared template for the Kiting Spots website.">
<meta name="description" content="{e(s['guide'][0][:150])}"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="192x192" href="/icon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="https://spots.kitingspots.com/{s['st']}/{s['slug']}/"><meta property="og:title" content="{e(s['name'])} kite spot guide"><meta property="og:image" content="https://spots.kitingspots.com/{s['st']}/{s['slug']}/{s['photos'][0]}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@400;600&display=swap"><style>{CSS}</style></head><body>
<header><div class="in"><a class="logo" href="https://kitingspots.com/"><img src="{ROOT}logo.png" alt="Rapture Kiteboarding home" width="400" height="368"></a><nav aria-label="Main"><a href="https://kitingspots.com/">Home</a><a class="map" href="https://map.kitingspots.com/?spot={s['st']}/{s['slug']}">Kite Map</a><a href="https://spots.kitingspots.com/">Spot Guides</a><a href="https://kitingspots.com/about">About</a></nav></div></header>
<main>{wave(NAVY,CREAM)}<section class="top"><div class="in"><h1>{e(s['name'])}</h1><p>{e(s['area'])}, {e(s['state'])}</p>{NOKITE if s['pid'] in ('43','45') else ''}
<dl>{''.join(f'<div><dt>{SKILL if k=='Skill' else e(k)}</dt><dd>{e(v)}</dd></div>' for k,v in s['facts'].items())}</dl>
<a class="btn" data-map="{at}" data-name="{e(s['name'])}" href="https://www.google.com/maps/search/?api=1&amp;query={at}">Get directions</a></div></section>
{wave(CREAM,SLATE)}<section class="pics"><div class="in">{''.join(f'<img data-full="{s['full'][i-1] if LIVE else p.replace('.jpg','-full.jpg')}" src="{p}" alt="{alt(i)}">' for i,p in enumerate(s['photos'],1))}</div></section>
{vs}<section class="wind"><div class="in"><h2>Forecast</h2>{wind}</div></section>
{wave(NAVY,CREAM)}<section class="guide"><div class="in"><h2>The guide</h2>{''.join(f'<p>{e(p)}</p>' for p in s['guide'])}
{near(s)}
<div class="go"><a class="btn" data-map="{at}" data-name="{e(s['name'])}" href="https://www.google.com/maps/search/?api=1&amp;query={at}">Get directions</a></div></div></section></main>
{wave(CREAM,NAVY)}<footer><div class="in"><div class="cols"><div><strong>Rapture Enterprises</strong><br>Woodman Point, Coogee, WA 6166<br><a href="mailto:adrift@kitingspots.com">adrift@kitingspots.com</a></div>
<nav aria-label="Footer"><a href="https://kitingspots.com/terms-and-conditions">Terms and Conditions</a><a href="https://kitingspots.com/faqs">Frequently Asked Questions</a><a href="https://kitingspots.com/privacy-policy">Privacy Policy</a><a href="https://kitingspots.com/insurance">Insurance</a></nav>
<div class="fb"><a class="btn" href="https://map.kitingspots.com/?spot={s['st']}/{s['slug']}">Back to Map</a><a class="ig" href="https://www.instagram.com/kitingspots/" target="_blank" rel="noopener" title="Instagram"><img src="/instagram.png" alt="Rapture on Instagram" width="40" height="40"></a><a class="btn" href="https://www.kitingspots.com/store">Support us</a></div></div>
<p>Rapture respectfully acknowledges the First Peoples of Australia, past, present, and emerging, on whose Land, Sea, and Waters we thrive. We honor their enduring spiritual and cultural connection to Country and recognize the shared responsibility of Traditional Owners, ourselves, and all who come to maintain and care for these sacred places.</p>
<p>© All rights reserved. Rapture Enterprises 2027. ABN: 40724313944</p></div></footer>'''+VIEW+COUNT+'</body></html>'
def skill_page(like):
  h=re.sub(r'(kitingspots\.com)/\?spot=[^"]*',r'\1',page(like)).replace('>Back to Map<','>The Kite Map<'); top=h[:h.index('<main>')]; bottom=h[h.index('<footer>'):]
  top=top.replace(f"<title>{e(like['name'])} kite spot guide</title>","<title>Kitesurfing skill levels</title>")
  import re
  top=re.sub(r'<link rel="canonical".*?\n','',top,flags=re.S)
  top=re.sub(r'<meta name="claude:search"[^>]*>\n','',top)
  top=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="What beginner, intermediate and advanced mean in our kite spot guides.">',top)
  ul=lambda *x:'<ul>'+''.join(f'<li>{i}</li>' for i in x)+'</ul>'
  lv=lambda c,n,intro,can,spots:f'<section class="lv {c}"><div class="in"><h2>{n}</h2><p>{intro}</p><h3>You can</h3>{ul(*can)}<h3>Spots that suit you</h3>{ul(*spots)}</div></section>'
  return top+f'''<main>{wave(NAVY,CREAM)}<section class="top"><div class="in"><h1>Skill levels</h1>
<p class="lead">Every spot guide has a skill rating. It’s about whether you can look after yourself there, not what tricks you can do. The worst hazard sets the rating, so butter flat water with a strong current isn’t a beginner spot.</p>
<p class="lead"><strong>Never had a lesson?</strong> None of these ratings are for you yet. Book in with a kite school first.</p></div></section>
{wave(CREAM,ORANGE)}{lv('b','Beginner','You’ve done your lessons, but you can’t always ride back to where you started.',
 ['<strong>Body drag</strong> back to your board and in to the beach. This one’s a must','Water start and ride short runs','Use your safety systems without thinking about it','Launch and land with someone helping you'],
 ['Calm water, shallow or deep','Cross-onshore or cross-shore wind that brings you back to the beach','A clear beach downwind to get out on, and an easy walk back up to your launch','Steady wind, with room to launch and land'])}
{wave(ORANGE,SLATE)}{lv('i','Intermediate','You ride upwind and get back to your launch every time.',
 ['Hold your ground upwind and turn both ways','Relaunch your kite from the water','Self-rescue and pack down in deep water','Pick a safe spot to launch and land'],
 ['Some chop or small waves','Tides and deeper water','Places where it’s a longer way back if something goes wrong'])}
{wave(SLATE,NAVY)}{lv('a','Advanced','You can look after yourself with nobody else around.',
 ['Ride confidently in strong or gusty wind, waves and current','Launch and land on your own in a tight space','Read the forecast, the tide and the water, and know when to stay on the beach'],
 ['Reef, rocks or big surf','Strong currents','Offshore wind','Remote beaches with no one to help'])}
{wave(NAVY,CREAM)}<section class="guide"><div class="in"><h2>Not a beginner spot, however calm it looks</h2>{ul('Offshore wind','Current or tide that can carry you past the last safe place to get out','Nothing but rocks, cliffs or mangroves downwind')}
<p>Conditions change, and a rating is only a guide. If you’re not sure, watch for a while, ask a local, and don’t kite alone.</p></div></section></main>
{wave(CREAM,NAVY)}'''+bottom
for s in json.load(open('spots.json')):
  p=pathlib.Path('index.html' if not LIVE else f"live/{s['st']}/{s['slug']}/index.html"); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(page(s)); print(p)
  if not LIVE: break  # the preview only shows the first spot

if LIVE:
  p=pathlib.Path('live/skill-levels/index.html');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(skill_page(json.load(open('spots.json'))[0]))

def list_page(like,title,intro,items):
  h=skill_page(like);top=h[:h.index('<main>')].replace('Kitesurfing skill levels',title).replace('What beginner, intermediate and advanced mean in our kite spot guides.',intro);bottom=h[h.index('<footer>'):]
  return top+f'''<main>{wave(NAVY,CREAM)}<section class="top"><div class="in"><h1>{e(title)}</h1><p>{e(intro)}</p><ul class="near">{''.join(f'<li><a href="{u}">{e(n)}</a></li>' for n,u in items)}</ul></div></section></main>{wave(CREAM,NAVY)}'''+bottom
if LIVE:
  A=json.load(open('spots.json'));sts=dict((x['st'],x['state']) for x in A)
  for st,nm in sts.items():
    L=sorted((x for x in A if x['st']==st),key=lambda x:x['name'].lower())
    pathlib.Path(f'live/{st}/index.html').write_text(list_page(A[0],f'{nm} kite spots',f'{len(L)} spot guides, with wind, tides, photos and video.',[(x['name'],f"/{st}/{x['slug']}/") for x in L]))
  pathlib.Path('live/index.html').write_text(list_page(A[0],'Australian kite spots','Pick a state to see its spot guides.',[(n,f'/{k}/') for k,n in sorted(sts.items(),key=lambda z:z[1])]))
