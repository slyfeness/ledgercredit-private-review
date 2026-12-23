import os,time,hashlib,json,sys
from pathlib import Path
import numpy as np,pyarrow.parquet as pq,torch,faiss
sys.path.insert(0,os.environ['R'])
import retrieval_server as upstream
F,Q,W=[Path(os.environ[k]) for k in ('F','Q','W')]
def load(p):return json.loads(Path(p).read_text())
def save(p,v):
 p=Path(p);tmp=p.with_suffix('.pending')
 tmp.write_text(json.dumps(v,ensure_ascii=False,indent=1))
 tmp.replace(p)
def digest(f):
 with open(f,'rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
def docid(i):return F/'passages'/f'{i:03}.parquet'
def text(t,b):return '"'+t+'"\n'+b
def texts(i):
 tab=pq.read_table(docid(i),columns=['title','body'],use_threads=False)
 return [text(t,b) for t,b in zip(tab.column('title').to_pylist(),tab.column('body').to_pylist())]
def encoder(query=False):
 return upstream.Encoder('e5',str(Q/'e5-base-v2'),'mean',256 if query else 512,True)
def tokenize(tok,strings):
 raw=tok.backend_tokenizer
 raw.no_padding();raw.no_truncation()
 enc=raw.encode_batch(['passage: '+s for s in strings])
 out=[];lens=[]
 for e in enc:
  x=e.ids;lens.append(len(x))
  assert x[-1]==tok.sep_token_id and x[0]==tok.cls_token_id
  out.append(x[:511]+[x[-1]] if len(x)>512 else x)
 return out,lens
@torch.inference_mode()
def embed(e,items):
 width=max(map(len,items))
 ids=np.full((len(items),width),e.tokenizer.pad_token_id,dtype=np.int64)
 mask=np.zeros_like(ids)
 for i,x in enumerate(items):ids[i,:len(x)]=x;mask[i,:len(x)]=1
 x=torch.from_numpy(ids).cuda()
 m=torch.from_numpy(mask).cuda()
 v=e.model(input_ids=x,attention_mask=m,token_type_ids=torch.zeros_like(x),return_dict=True)
 z=upstream.pooling(v.pooler_output,v.last_hidden_state,m,'mean')
 return torch.nn.functional.normalize(z,dim=-1).float().cpu().numpy()
def blocks(e,ss):
 for a in range(0,len(ss),4096):
  seq,lens=tokenize(e.tokenizer,ss[a:a+4096])
  order=sorted(range(len(seq)),key=lambda i:len(seq[i]))
  for j in range(0,len(order),128):
   ids=order[j:j+128]
   yield [a+i for i in ids],[seq[i] for i in ids],[lens[i] for i in ids]
def prefetch(e,ss):
 from concurrent.futures import ThreadPoolExecutor
 from itertools import islice
 it=iter(blocks(e,ss))
 def nexts():return list(islice(it,32))
 with ThreadPoolExecutor(1) as p:
  future=p.submit(nexts)
  while True:
   group=future.result()
   if not group:return
   future=p.submit(nexts)
   yield from group
