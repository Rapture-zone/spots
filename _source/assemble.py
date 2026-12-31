"""Join pins, guides, quick facts, photos and directions into spots.json. Run: python3 assemble.py wa nt ..."""
import json,re,sys,os,math,glob
from photos import pins,REPO,AB
ST={v:k for k,v in AB.items()}
G=json.load(open('guides.json'));OLD=json.load(open('oldfacts.json'));PH=json.load(open('photos.json'))
PIN={p[0]:p for p in pins}
VID=json.load(open('videos.json'))   # pin -> video id
DIR={a:(float(b),float(c)) for a,b,c in (x.split(',') for x in open('dirs.txt').read().split())}
BADDIR={'dwyers-leap','dunes-beach','sandys-ladder'}
slug=lambda n:'kennet-river' if n=='Kennett River' else 'point-impossible' if n=='Point Impossible Beach' else re.sub(r'[^a-z0-9]+','-',re.sub(r"['’]",'',n.lower())).strip('-')
from match import nz
OP={}
_km=lambda a,b:math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*111.2*math.cos(math.radians(a[0])))
SLUGVID={v[0]:k for k,v in OLD.items()}
PH['bf']=dict(st='sa',photos=['blackfellows-1.jpg','blackfellows-2.jpg']);PIN['bf']=['bf','Black Fellows Caves','South Australia','-37.950771','140.470057','']
PH['shs']=dict(st='nsw',photos=['shell-harbour-south-beach-1.jpg','shell-harbour-south-beach-2.jpg']);PIN['shs']=['shs','Shellharbour South Beach','New South Wales','-34.5831983','150.8722808','']  # no map pin yet, location from the drone file
VID['shs']='WmPgBHaOrvs'
MAN={'port-lincoln':'724','port-gibbon':'722','southport-beach':'731','kennet-river':'121','goolwa-beach':'701','port-hughes':'723','black-fellows-caves':'bf','baird-bay':'680'}
def op(s):
  return MAN.get(s) or min((p for p in pins if p[2] in('South Australia','Victoria')),key=lambda p:_km((float(p[3]),float(p[4])),DIR[s]))[0]
K=['Wind','Season','Water','Skill','Ideal tide','Launch space','Hazards']
def clean(t,title):
  t=re.sub(r'\bbear the wrath','bear the wrath',t)
  ps=[re.sub(r'\s+',' ',x).strip() for x in re.split(r'\n+',t)];ps=[x for x in ps if x]
  if ps and len(ps[0])<90 and not re.match(r'(Welcome|Just|Tucked|Sitting)\b',ps[0]) and not re.search(r'[.!?]$',ps[0]): ps=ps[1:]
  out=[]
  for x in ps:
    if x.startswith('#') or x=='Camping' or re.fullmatch(r'(\+\d+|Directions|Wikipedia|The Margaret River Region|[\w .&-]{2,40}\n?\+\d+)',x): continue
    out.append(x)
  return out
FIX=json.load(open('guide_fixes.json')) if os.path.exists('guide_fixes.json') else {}
def load(sts):
  S=[]
  for st in sts:
    for l in [l for q in sorted(glob.glob(f'data/{st}*.txt')) for l in open(q)]:
      if l.startswith('#') or not l.strip(): continue
      f=l.rstrip('\n').split('|');pid,name,area,skill=f[:4]
      if pid[0]=='@': v=SLUGVID[pid[1:]];pid=op(pid[1:])
      else: v=VID[pid]
      v=v;p=PIN[pid];old=OLD.get(v)
      o={}
      if old:
        for x in old[1]:
          k,val=x.split(':',1);k={'Ideal Tide':'Ideal tide','Launch Space':'Launch space'}.get(k.strip(),k.strip())
          if k in K:o[k]=val.strip()
      for k,val in zip(['Wind','Season','Water','Ideal tide','Launch space','Hazards'],f[4:]):
        if val.strip()=='-': o.pop(k,None)
        elif val.strip(): o[k]=val.strip()
      o['Skill']=skill;assert 'Wind' in o and 'Hazards' in o,(pid,name,o)
      p=[*p];
      if pid=='121': p[3],p[4]=DIR['kennet-river']  # its map pin sits at Skenes Creek
      if pid=='691': p[3],p[4]=DIR['coorong-lookout']  # people go to the lookout, map pin is where it was filmed
      ph=PH[pid];n=ph['photos'][:2]
      if pid=='15': n=[ph['photos'][0],ph['photos'][2]]
      g=clean(G[v][1],name)
      for a,b in FIX.get(pid,[]):
        assert any(a in x for x in g),(name,a);g=[x.replace(a,b).strip() for x in g];g=[x for x in g if x]
      d=dict(pid=pid,st=st,state=ST[st],name=name,slug=slug(name),area=area,lat=float(p[3]),lon=float(p[4]),video=None if v.startswith('nv-') else v,
        facts={k:o[k] for k in K if k in o},guide=g,src=[(ph['st'],x) for x in n],
        photos=[f'{slug(name)}-{i}.jpg' for i in range(1,len(n)+1)],full=[f"https://rapture-zone.github.io/{REPO[ph['st']]}/{ph['st']}/{x}" for x in n])
      if old and old[0] in DIR and old[0] not in BADDIR: d['directions']=DIR[old[0]]
      if pid=='80': d['directions']=(-34.2558987,115.0279612)  # Cosy Corner car park, the link Jaso gave
      if pid=='70': d['directions']=(-33.236265,115.715823)  # link Jaso gave
      S.append(d)
  km=lambda a,b:math.hypot((a['lat']-b['lat'])*111.2,(a['lon']-b['lon'])*111.2*math.cos(math.radians(a['lat'])))
  for a in S:
    n=sorted((km(a,b),b['name'],b['st'],b['slug']) for b in S if b is not a)[:3]
    a['near']=[[x,str(max(1,round(k))),f'/{t}/{s}/'] for k,x,t,s in n if k<150]
  u=[(a['st'],a['slug']) for a in S];assert len({a['pid'] for a in S})==len(S),[a['name'] for a in S if [b['pid'] for b in S].count(a['pid'])>1]
  assert len(u)==len(set(u)),[x for x in u if u.count(x)>1]
  return S
if __name__=='__main__':
  S=load(sys.argv[1:]);json.dump(S,open('spots.json','w'),ensure_ascii=False,indent=1);print(len(S))
