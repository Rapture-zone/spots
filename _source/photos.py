import re,json,collections,shutil,os
from match import pins,g,res,nz
AB={'Western Australia':'wa','South Australia':'sa','Northern Territory':'nt','New South Wales':'nsw','Queensland':'qld','Victoria':'vic','Tasmania':'tas'}
REPO={'wa':'photos-west','sa':'photos-west','nt':'photos-west','nsw':'photos-east','qld':'photos-east','vic':'photos-south','tas':'photos-south'}
F={p[0]:list(g[res[p[0]][1]]['f']) for p in pins if p[0] in res}
used={i for _,i in res.values()}
def grp(st,raw):
  i=next(i for i,x in enumerate(g) if x['st']==st and x['raw'].strip().lower()==raw);used.add(i);return g[i]['f']
pid=lambda n,st:next(p[0] for p in pins if p[1]==n and p[2]==st)
W,S,V,Q='Western Australia','South Australia','Victoria','Queensland'
F[pid('Freebeach',W)]=grp(W,'freebeach port denison');F[pid('Gnaraloo Bay',W)]=grp(W,'gnaraloo bay- gnaraloo');F[pid('Sandys Ladder',W)]=grp(W,'sandys ladder port denison')
F[pid('Brown Bay',V)]=grp(S,'brown bay - port macdonnell');F[pid('Hervey Bay',Q)]=grp(Q,'urangan')
F['62'],F['92']=F['92'],F['62']  # Town Beach: 62 is Exmouth, 92 is Broome
for n,st,raw in [('Haycock Point',S,'hayock point'),('Glenn Point',S,'glen point'),('Gull Rock',S,'gull rock - adelaide'),('Skenes Creek',V,'skenes creek - apollo bay'),('Kennet River',V,'kennet river 2')]: F[pid(n,st)]+=grp(st,raw)
slug=lambda n:re.sub(r'[^a-z0-9]+','-',re.sub(r"['’]",'',n.lower())).strip('-')
c=collections.Counter((p[2],slug(re.sub(r'\s*\(\d+\)','',p[1]))) for p in pins if p[0] in F)
def key(p):
  s=slug(re.sub(r'\s*\(\d+\)','',p[1]));
  return s if c[(p[2],s)]==1 else f"{s}-{p[0]}"
order=lambda f:(int((re.search(r'\((\d+)\)|(\d)\.\w+$',f) or [0,1,None])[1] or 1) if re.search(r'\((\d+)\)',f) else 1,f)
OUT={p[0]:(AB[p[2]],key(p),sorted(F[p[0]],key=order)) for p in pins if p[0] in F}
EXTRA=[(AB[x['st']],slug(x['raw']),sorted(x['f'],key=order)) for i,x in enumerate(g) if i not in used and not re.match(r'dji_|unknown|port douglas',x['raw'].strip().lower())]
SKIP=[f for i,x in enumerate(g) if i not in used and re.match(r'dji_|unknown|port douglas',x['raw'].strip().lower()) for f in x['f']]
