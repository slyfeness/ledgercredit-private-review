import os,time,json,hashlib,numpy as np,pyarrow.parquet as pq
from pathlib import Path
F=Path(os.environ['F'])
def load(f):return json.loads(f.read_text())
def write(f,data):
 p=f.with_suffix('.pending');p.write_text(json.dumps(data,ensure_ascii=False));p.replace(f)
def digest(buf):return hashlib.sha256(buf).hexdigest()
ends=np.cumsum([0]+[load(F/'passages'/f'{i:03}.json')['chunks'] for i in range(256)]).tolist()
assert ends[-1]==14177212
pending=set(range(256))
while pending:
 changed=False
 for i in sorted(pending):
  src=Path(f'parts/{i:03}.faiss');meta=src.with_suffix('.json')
  if not meta.exists():continue
  j=load(meta);r=i//64
  rec=Path(f'fast/{i:03}.json');dest=Path(f'fast/card{r}.fp16')
  if rec.exists() and dest.exists() and load(rec)['src']==j['sha256']:
   pending.remove(i);continue
  raw=src.read_bytes()
  assert digest(raw)==j['sha256'] and raw[:4]==b'IxFI'
  v=np.frombuffer(raw,dtype='<f4',offset=45).reshape(-1,768)
  assert len(v)==j['rows']==ends[i+1]-ends[i]
  start=(ends[i]-ends[r*64])*1536
  half=v.astype('<f2').tobytes()
  assert np.array_equal(v,np.frombuffer(half,dtype='<f2').reshape(-1,768))
  with open(dest,'r+b' if dest.exists() else 'w+b') as f:
   f.seek(start);assert f.write(half)==len(half);f.flush();f.seek(start)
   assert f.read(len(half))==half
  write(rec,dict(index=i,card=r,offset=start,rows=len(v),src=j['sha256'],sha=digest(half)))
  pending.remove(i);changed=True
  print(i,len(pending),flush=True)
 if not changed:time.sleep(15)
write(Path('fast/layout.json'),dict(ends=ends,dims=768,splits=[ends[i] for i in (0,64,128,192,256)]))
