from common import *
import random,concurrent.futures
def reencode():
 t=time.perf_counter()
 faiss.omp_set_num_threads(2)
 e=encoder()
 chosen=set(random.Random(20261222).sample(range(14177212),1000))
 ends=[0];trunc=tokens=longest=0
 records=[];files=[]
 for i in range(256):
  meta=load(f'parts/{i:03}.json')
  file=Path(f'parts/{i:03}.faiss')
  assert meta['passage']==load(docid(i).with_suffix('.json'))['sha256']
  assert meta['rows']==load(docid(i).with_suffix('.json'))['chunks']
  assert file.stat().st_size==meta['rows']*768*4+45
  assert meta['rank']==i%4
  files.append(meta['sha256']+'  '+str(file)+'\n')
  proof=load(f'parts/{i:03}.sample.json')
  src=Path('cache/checks')/f'{i:03}.npz'
  for _ in range(50):
   if src.exists():break
   time.sleep(1)
  with np.load(src,allow_pickle=False) as arr, file.open('rb') as fp:
   for k,p in enumerate(proof):
    seq=[row[:l] for row,l in zip(arr[f'ids{k}'],arr[f'lens{k}'])]
    z=embed(e,seq)
    for j in p['check']:
     fp.seek(45+3072*j)
     v=np.frombuffer(fp.read(3072),'<f4')
     u=z[p['ix'].index(j)]
     records.append(dict(i=i,j=j,global_id=ends[-1]+j,equal=bool(np.array_equal(v,u)),max_abs=float(np.max(np.abs(v-u))),cos=float(u@v/(np.linalg.norm(v)*np.linalg.norm(u)))))
  ends.append(ends[-1]+meta['rows'])
  trunc+=meta['truncated'];tokens+=meta['tokens'];longest=max(longest,meta['longest'])
  if i%64==63:print('reencode',i,ends[-1],len(records),flush=True)
 assert ends[-1]==14177212 and {r['global_id'] for r in records}==chosen and len(records)==1000
 save('reencode.json',records)
 assert all(r['equal'] for r in records),'inspect reencode.json'
 save('alignment.json',dict(ends=ends[1:],rows=ends[-1],truncated=trunc,tokens=tokens,longest=longest,sampled=1000,exact=sum(x['equal'] for x in records),seconds=time.perf_counter()-t))
 del e
 torch.cuda.empty_cache()
 return files
def check_fast(engine,files):
 layout=engine.layout
 ends=layout['ends']
 assert ends==[0]+load('alignment.json')['ends']
 def verify(r):
  a=engine.arrays[r]
  for i in range(r*64,r*64+64):
   d=load(f'fast/{i:03}.json')
   s=ends[i]-ends[r*64]
   assert d['src']==load(f'parts/{i:03}.json')['sha256']
   assert d['offset']==s*1536 and d['card']==r and d['rows']==ends[i+1]-ends[i]
   assert hashlib.sha256(memoryview(a[s:s+d['rows']]).cast('B')).hexdigest()==d['sha']
  return hashlib.sha256(memoryview(a).cast('B')).hexdigest()+f'  fast/card{r}.fp16\n'
 with concurrent.futures.ThreadPoolExecutor(4) as ex:files.extend(ex.map(verify,range(4)))
 files.append(digest('fast/layout.json')+'  fast/layout.json\n')
 Path('SHA256SUMS').write_text(''.join(files))
 print('verified persisted shards and fast layout',len(files))
