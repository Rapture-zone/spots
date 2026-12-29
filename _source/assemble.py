"""Join pins, guides, quick facts, photos and directions into spots.json. Run: python3 assemble.py wa nt ..."""
import json,re,sys,os,math
from photos import pins,REPO,AB
ST={v:k for k,v in AB.items()}
G=json.load(open('guides.json'));OLD=json.load(open('oldfacts.json'));PH=json.load(open('photos.json'))
PIN={p[0]:p for p in pins}
DIR={a:(float(b),float(c)) for a,b,c in (x.split(',') for x in open('dirs.txt').read().split())}
BADDIR={'dwyers-leap','dunes-beach','sandys-ladder'}
VID=json.load(open('videos.json'))   # pin -> video id
slug=lambda n:re.sub(r'[^a-z0-9]+','-',re.sub(r"['’]",'',n.lower())).strip('-')
K=['Wind','Season','Water','Skill','Ideal tide','Launch space','Hazards']
def clean(t,title):
  ps=[re.sub(r'\s+',' ',x).strip() for x in re.split(r'\n+',t)];ps=[x for x in ps if x]
  if ps and len(ps[0])<90 and not re.match(r'(Welcome|Just|Tucked|Sitting)\b',ps[0]) and not re.search(r'[.!?]$',ps[0]): ps=ps[1:]
  out=[]
  for x in ps:
    if re.fullmatch(r'(\+\d+|Directions|Wikipedia|The Margaret River Region|[\w .&-]{2,40}\n?\+\d+)',x): continue
    out.append(x)
  return out
FIX=json.load(open('guide_fixes.json')) if os.path.exists('guide_fixes.json') else {}
def load(sts):
  S=[]
  for st in sts:
    for l in open(f'data/{st}.txt'):
      if l.startswith('#') or not l.strip(): continue
      f=l.rstrip('\n').split('|');pid,name,area,skill=f[:4];v=VID[pid];p=PIN[pid];old=OLD.get(v)
      o={}
      if old:
        for x in old[1]:
          k,val=x.split(':',1);k={'Ideal Tide':'Ideal tide','Launch Space':'Launch space'}.get(k.strip(),k.strip())
          if k in K:o[k]=val.strip()
      for k,val in zip(['Wind','Season','Water','Ideal tide','Launch space','Hazards'],f[4:]):
        if val.strip()=='-': o.pop(k,None)
        elif val.strip(): o[k]=val.strip()
      o['Skill']=skill;assert 'Wind' in o and 'Hazards' in o,(pid,name,o)
      ph=PH[pid];n=ph['photos'][:2]
      if pid=='15': n=[ph['photos'][0],ph['photos'][2]]
      g=clean(G[v][1],name)
      for a,b in FIX.get(pid,[]):
        assert any(a in x for x in g),(name,a);g=[x.replace(a,b).strip() for x in g];g=[x for x in g if x]
      d=dict(pid=pid,st=st,state=ST[st],name=name,slug=slug(name),area=area,lat=float(p[3]),lon=float(p[4]),video=v,
        facts={k:o[k] for k in K if k in o},guide=g,src=[(ph['st'],x) for x in n],
        photos=[f'{slug(name)}-{i}.jpg' for i in range(1,len(n)+1)],full=[f"https://rapture-zone.github.io/{REPO[ph['st']]}/{ph['st']}/{x}" for x in n])
      if old and old[0] in DIR and old[0] not in BADDIR: d['directions']=DIR[old[0]]
      S.append(d)
  km=lambda a,b:math.hypot((a['lat']-b['lat'])*111.2,(a['lon']-b['lon'])*111.2*math.cos(math.radians(a['lat'])))
  for a in S:
    n=sorted((km(a,b),b['name'],b['st'],b['slug']) for b in S if b is not a)[:3]
    a['near']=[[x,str(max(1,round(k))),f'/{t}/{s}/'] for k,x,t,s in n if k<150]
  u=[(a['st'],a['slug']) for a in S];assert len(u)==len(set(u)),[x for x in u if u.count(x)>1]
  return S
if __name__=='__main__':
  S=load(sys.argv[1:]);json.dump(S,open('spots.json','w'),ensure_ascii=False,indent=1);print(len(S))
