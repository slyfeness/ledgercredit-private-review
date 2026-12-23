from common import *
rank=int(sys.argv[1]);pilot=sys.argv[2]=='pilot'
assert torch.cuda.device_count()==1
cfg=load('CPU.json')
e=encoder()
print('model',torch.cuda.get_device_name(),rank,flush=True)
import random
chosen=set(random.Random(20261222).sample(range(14177212),1000))
starts=np.cumsum([0]+[load(docid(i).with_suffix(".json"))["chunks"] for i in range(256)]).tolist()
manifest={Path(n).stem:h for h,n in (line.split() for line in (F/'PASSAGES_SHA256SUMS').read_text().splitlines())}
assert digest(F/'PASSAGES_SHA256SUMS')==cfg['source_manifest']
finger=digest('CPU.json')+'_'+digest('common.py')+'_'+digest('encode.py')
for i in range(rank,4 if pilot else 256,4):
 start=starts[i]
 sample={k-start for k in chosen if k>=start}
 proofs=[]
 base=Path(f'parts/{i:03}.faiss');meta=base.with_suffix('.json')
 if meta.is_file():
  row=load(meta)
  assert row['fingerprint']==finger and digest(base)==row['sha256']
  continue
 t=time.monotonic()
 assert digest(docid(i))==manifest[f'{i:03}']
 ss=texts(i)
 if pilot:
  tiny=ss[:32]
  x,_=tokenize(e.tokenizer,tiny);z=embed(e,x)
  actual=e.encode(tiny,is_query=False)
  check=float(np.max(np.abs(z-actual)))
  print('comparison',check,flush=True)
  assert np.array_equal(z,actual)
 X=np.empty((len(ss),768),np.float32)
 seen=np.zeros(len(ss),bool)
 trunc=longest=total=0
 for ix,seq,lens in prefetch(e,ss):
  trunc+=sum(n>512 for n in lens);longest=max(longest,max(lens));total+=sum(lens)
  if sample.intersection(ix):proofs.append(dict(ix=ix,check=sorted(sample.intersection(ix))))
  X[ix]=embed(e,seq)
  assert not seen[ix].any()
  seen[ix]=True
 assert seen.all() and np.isfinite(X).all()
 norms=np.linalg.norm(X,axis=1)
 assert np.allclose(norms,1,atol=.002)
 index=faiss.IndexFlatIP(768);index.add(X)
 tmp=base.with_suffix('.building');faiss.write_index(index,str(tmp));tmp.replace(base)
 assert np.array_equal(faiss.read_index(str(base)).reconstruct_n(0,len(X)),X)
 row=dict(shard=i,rank=rank,rows=len(ss),truncated=trunc,longest=longest,tokens=total,sha256=digest(base),passage=manifest[f'{i:03}'],fingerprint=finger,seconds=time.monotonic()-t,model_check=check if pilot else None,job=os.environ['SLURM_JOB_ID']+'.'+os.environ['SLURM_STEP_ID'])
 save(Path(f"parts/{i:03}.sample.json"),proofs)
 save(meta,row);print(i,row['rows'],trunc,row['seconds'],flush=True)
