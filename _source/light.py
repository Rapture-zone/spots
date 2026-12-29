"""Make the lighter page copies (1600 px) from the originals into the spots repository."""
import json,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from photos import REPO
J=[]
for s in json.load(open('spots.json')):
  for (st,x),n in zip(s['src'],s['photos']):
    d=f"live/{s['st']}/{s['slug']}";os.makedirs(d,exist_ok=True);J.append((f"/home/claude/{REPO[st]}/{st}/{x}",f'{d}/{n}'))
def go(j):
  im=Image.open(j[0]);icc=im.info.get('icc_profile');im=im.convert('RGB');im.thumbnail((1600,1600));im.save(j[1],quality=78,optimize=True,progressive=True,icc_profile=icc)
list(ThreadPoolExecutor(4).map(go,J));print(len(J))
