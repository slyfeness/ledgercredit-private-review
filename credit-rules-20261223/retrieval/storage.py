import mmap,os,time,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

def read_half(layout):
 start=time.perf_counter()
 arrays=[np.ndarray((int(n),768),buffer=mmap.mmap(-1,int(n)*1536),dtype='<f2') for n in np.diff(layout['splits'])]
 sz=8<<20
 direct=os.getenv('DIRECT_IO','0')=='1'
 readers=int(os.environ.get('READERS','16'))
 def read(r,start):
  view=memoryview(arrays[r]).cast('B')[start:start+sz]
  name=f'fast/card{r}.fp16'
  nbytes=len(view)
  if direct:
   fd=os.open(name,os.O_RDONLY|os.O_DIRECT)
   try:
    if os.preadv(fd,[view],start)!=nbytes:raise IOError('Short direct read')
   finally:os.close(fd)
  else:
   with open(name,'rb',buffering=0) as handle:
    handle.seek(start)
    while view:
     got=handle.readinto(view)
     if not got:raise EOFError((r,start))
     view=view[got:]
  return nbytes
 with ThreadPoolExecutor(readers) as pool:
  tasks=[]
  for r,arr in enumerate(arrays):
   assert arr.nbytes==Path(f'fast/card{r}.fp16').stat().st_size
  for offset in range(0,max(a.nbytes for a in arrays),sz):
   for r,a in enumerate(arrays):
    if offset<a.nbytes:tasks.append(pool.submit(read,r,offset))
  total=sum(f.result() for f in tasks)
 assert total==sum(a.nbytes for a in arrays)
 meta=dict(read_seconds=time.perf_counter()-start,bytes=total,direct_io=direct,streams=readers)
 print('read',meta,flush=True)
 return arrays,meta
