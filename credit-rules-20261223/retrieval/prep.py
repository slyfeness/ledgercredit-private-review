from common import *
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained(Q/'e5-base-v2',local_files_only=True)
out=Path('cache/checks')
out.mkdir(exist_ok=True)
pending=set(range(256))
while pending:
 changed=False
 for i in sorted(pending):
  src=Path(f'parts/{i:03}.json')
  if not src.exists():continue
  dest=out/f'{i:03}.npz'
  if dest.exists():
   pending.remove(i);continue
  proofs=load(f'parts/{i:03}.sample.json')
  pf=pq.ParquetFile(docid(i))
  assert load(src)['rows']==pf.metadata.num_rows
  # Fetch the original source rows of the exact encoding minibatches.
  groups=sorted({j//512 for proof in proofs for j in proof['ix']})
  rows={}
  for g in groups:
   tab=pf.read_row_group(g,columns=['title','body'],use_threads=False)
   for k,(title,body) in enumerate(zip(*[c.to_pylist() for c in tab.columns])):
    rows[g*512+k]=text(title,body)
  tensors={}
  for z,proof in enumerate(proofs):
   seq,_=tokenize(tok,[rows[j] for j in proof['ix']])
   ids=np.zeros((len(seq),max(map(len,seq))),dtype='int32')
   for y,x in enumerate(seq):ids[y,:len(x)]=x
   tensors[f'ids{z}']=ids
   tensors[f'lens{z}']=np.array(list(map(len,seq)))
  tmp=out/f'{i:03}.partial.npz'
  np.savez(tmp,**tensors)
  tmp.replace(dest)
  pending.remove(i);changed=True
  print(i,len(pending),flush=True)
 if not changed:time.sleep(8)
