import hashlib,concurrent.futures
from sources import *
d=P('RESULT')
en=get(d/'ENGINE.json')
def weight(name):
 p=P(en['model'])/name
 assert [p.stat().st_size,p.stat().st_mtime]==en['weights'][name]
 h=hashlib.sha256()
 with p.open('rb') as f:
  for part in iter(lambda:f.read(8<<20),b''):h.update(part)
 return name,h.hexdigest()
with concurrent.futures.ThreadPoolExecutor(3) as pool:w=dict(pool.map(weight,en['weights']))
write(d/'WEIGHT_SHA256.json',w)
print(len(w),'shards')
