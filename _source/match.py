import json,glob,re,collections,difflib
f=glob.glob('/tmp/claude-tool-results/*/mcp-remote-devices-device_list_dir-bqv*.txt')[0]
fs=[x['name'] for x in json.load(open(f))['entries'] if x['type']=='file']
t=json.load(open(glob.glob('/tmp/claude-tool-results/*/toolu_01YAVHDeNtcwaRpD4sF55mLS*.json')[0]))[0]['text']
pins=[l.split('\t') for l in json.JSONDecoder().raw_decode(t)[0].split('\n')]
def nz(s): return re.sub(r'[^a-z0-9]+',' ',re.sub(r"['’.]",'',s.lower())).strip()
G=collections.defaultdict(list)
for n in fs:
  d,b=n.rsplit('/',1);b=re.sub(r'\.\w+$','',b)
  k=re.sub(r'\s*\(\d+\)\s*$','',b)
  if d.endswith('South Australia'): k=re.sub(r'(?<=[a-zA-Z])\s*[-_]?\s*\d{1,2}$','',k)
  G[(d,k.strip().lower())].append(n)
g=[{'st':d.replace('Uploaded/',''),'up':d.startswith('Up'),'k':nz(k),'parts':[nz(p) for p in k.split(' - ')],'f':v,'raw':k} for (d,k),v in G.items()]
used=set();res={};strip=lambda s:re.sub(r'\b(beach|river|mouth|lake|point|bay|the|campground)\b|\s','',s).rstrip('s')
def go(test,label):
  for p in pins:
    if p[0] in res: continue
    c=[i for i,x in enumerate(g) if i not in used and x['st']==p[2] and test(nz(p[1]),x)]
    if c: res[p[0]]=(label,c[0]);used.add(c[0])
go(lambda a,x:x['k']==a,'exact');go(lambda a,x:a in x['parts'],'exact')
go(lambda a,x:strip(a) and strip(a) in [strip(q) for q in x['parts']+[x['k']]],'likely')
go(lambda a,x:max(difflib.SequenceMatcher(None,a,q).ratio() for q in x['parts']+[x['k']])>.84,'likely')
if __name__=='__main__':
  print(len(pins),'groups',len(g));c=collections.Counter((p[2],res.get(p[0],('none',))[0]) for p in pins)
  for k in sorted(c):print(k,c[k])
  print('enough photos (2+):',sum(len(g[i]['f'])>1 for _,i in res.values()),'one:',[g[i]['f'] for _,i in res.values() if len(g[i]['f'])==1])
  print('from Uploaded:',sum(g[i]['up'] for _,i in res.values()))
  print('LIKELY',[(p[1],g[res[p[0]][1]]['raw']) for p in pins if res.get(p[0],('',))[0]=='likely'])
  print('NONE',[(p[1],p[2]) for p in pins if p[0] not in res])
  print('LEFT',[(x['st'],x['raw'],len(x['f'])) for i,x in enumerate(g) if i not in used])
