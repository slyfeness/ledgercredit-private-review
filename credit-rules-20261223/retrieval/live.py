"""4-way exact inner product, E5 query encoder and unchanged Search-R1 API."""
from common import *
import threading,bisect,gc
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from types import SimpleNamespace
from fastapi import HTTPException
clock=time.perf_counter

class Corpus:
 def __init__(self):
  self.ends=load('fast/layout.json')['ends'][1:]
  assert len(self.ends)==256 and self.ends[-1]==14177212
 def __len__(self):return self.ends[-1]
 @lru_cache(256)
 def file(self,i):
  return pq.ParquetFile(docid(i),memory_map=True)
 @lru_cache(96)
 def group(self,i,j):
  return self.file(i).read_row_group(j,columns=['title','body'],use_threads=False)
 def __getitem__(self,k):
  if not 0<=k<len(self):raise IndexError(k)
  i=bisect.bisect_right(self.ends,k)
  row=k-(self.ends[i-1] if i else 0)
  g=self.group(i,row//512)
  return dict(id=str(k),contents=text(g['title'][row%512].as_py(),g['body'][row%512].as_py()))

from storage import read_half
class Card:
 def __init__(self,r):
  self.pool=ThreadPoolExecutor(1)
  self.r=r
  self.res=self.idx=None
 def operate(self,action,data=None,k=None):
  torch.cuda.set_device(self.r)
  if action=='drop':
   self.idx=None
   self.res=None
   torch.cuda.synchronize()
   return
  if action=='load':
   assert self.idx is None
   self.res=faiss.StandardGpuResources()
   self.res.setTempMemory(256*1024**2)
   cfg=faiss.GpuIndexFlatConfig()
   cfg.device=self.r;cfg.useFloat16=k
   self.idx=faiss.GpuIndexFlatIP(self.res,768,cfg)
   # FAISS add API expects float*. Widen losslessly in RAM, no FP32 disk reads.
   self.idx.add(data.astype('float32'))
   torch.cuda.synchronize()
   assert self.idx.ntotal==len(data)
   return self.idx.ntotal
  if action=='search':return self.idx.search(data,k)
  raise ValueError(action)

def used():
 return [int(t-f) for f,t in (torch.cuda.mem_get_info(i) for i in range(4))]

class Engine:
 def __init__(self,prefetched=None):
  t=clock()
  self.layout=load('fast/layout.json')
  self.corpus=Corpus()
  self.cards=[Card(r) for r in range(4)]
  self.lock=threading.Lock()
  self.on=False
  with ThreadPoolExecutor(1) as pool:
   future=prefetched if prefetched is not None else pool.submit(read_half,self.layout)
   assert torch.cuda.device_count()==4
   self.encoder=encoder(True)
   self.encoder.encode(['London'])
   u=clock()
   self.arrays,read_meta=future.result()
   io=clock()-t
  self.startup=dict(model=u-t,parallel_load=io,**read_meta)
  print('RAM ready',self.startup,flush=True)
  self.startup['load']=self.resident(True)
  self.startup['init']=clock()-t
  print('GPU ready',self.startup,flush=True)
 def call(self,op,args,k=None):
  jobs=[c.pool.submit(c.operate,op,args[i],k) for i,c in enumerate(self.cards)]
  return [f.result() for f in jobs]
 def resident(self,want,half=True):
  with self.lock:
   start=clock();before=used();old=self.on
   if want and not self.on:
    n=self.call('load',self.arrays,half)
    assert sum(n)==len(self.corpus)
   if self.on and not want:
    self.call('drop',[None]*4)
    gc.collect()
    torch.cuda.empty_cache()
   self.on=want
   after=used()
   return dict(resident=self.on,changed=old!=want,seconds=clock()-start,used_device_bytes_before=before,used_device_bytes_after=after)
 def search(self,emb,k):
  pairs=self.call('search',[emb]*4,k)
  s=np.hstack([a for a,b in pairs])
  ids=np.hstack([b.astype(np.int64)+off for (a,b),off in zip(pairs,self.layout['splits'])])
  order=np.argsort(-s,axis=1,kind='stable')[:,:k]
  return tuple(np.take_along_axis(v,order,axis=1) for v in (s,ids))
 def batch_search(self,query_list,num,return_score):
  with self.lock:
   if not self.on:raise HTTPException(503,'Index is not GPU resident')
   if not 1<=num<=2048:raise HTTPException(422,'Invalid topk')
   rows=[];scores=[]
   for offset in range(0,len(query_list),512):
    v=self.encoder.encode(query_list[offset:offset+512],is_query=True)
    s,ids=self.search(v,num)
    scores.extend(s.tolist())
    rows.extend([[self.corpus[int(k)] for k in row] for row in ids])
   return (rows,scores) if return_score else rows

class ResidencyRequest(upstream.BaseModel):
 resident:bool

@upstream.app.post('/go2/retrieval-residency')
def residency(update:ResidencyRequest):
 return upstream.retriever.resident(update.resident)

@upstream.app.get('/health')
def health():
 return dict(resident=upstream.retriever.on,rows=len(upstream.retriever.corpus),topk=upstream.config.retrieval_topk,startup=upstream.retriever.startup)

def configure(prefetched=None):
 upstream.config=SimpleNamespace(retrieval_topk=int(os.getenv('TOPK','3')))
 upstream.retriever=Engine(prefetched)
 return upstream.app
