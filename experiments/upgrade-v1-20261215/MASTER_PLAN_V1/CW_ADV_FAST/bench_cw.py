"""Offline CPU comparison against an unmodified, fixed CW implementation."""
from pathlib import Path
import os,json,time,hashlib,inspect,statistics
import torch,numpy as np
from verl.trainer.ppo import core_algos as core
from cw_adv_fast import compute_cw_grpo_advantage as fast
ref=core.get_adv_estimator_fn('cw-grpo')
out=Path(__file__).parent
def sha(x):return hashlib.sha256(x).hexdigest()
def source(fn):
 s=inspect.getsource(fn)
 return s[s.index('def compute_cw_grpo_advantage('):]
assert sha(source(ref).encode())=='e24be03cd0fc31033c174b74a95af94ecf4d619cf60cd144e0a285bdd796e2a9'
assert source(fast).replace('            mask_row = eos_mask[i].tolist()\n','').replace('if mask_row[t] == 1:', 'if eos_mask[i, t] == 1:')==source(ref)
d=Path('cases/fast/master-v1/bench/01-projection/CW-GRPO-4B/attempt-3')
def prepare():
 obj=json.loads((d/'cw-advantage-input.json').read_bytes())
 m=torch.tensor(obj['eos_mask'],dtype=torch.long)
 assert tuple(m.shape)==(128,65536) and int(m.sum())==114899
 # This argument is unused by the official CW estimator. Restore it too from the same export.
 tlr=torch.empty_like(m,dtype=torch.float32)
 check=[torch.empty_like(tlr,dtype=torch.float64) for _ in range(2)]
 for i in range(128):
  row=json.loads((d/('trajectory-%03d.json'%(i+1))).read_bytes())['rows'][0]
  assert row['batch_row']==i and row['uid']==obj['index'][i]
  t=row['tensors']
  assert t['response_mask']==obj['eos_mask'][i]
  tlr[i]=torch.tensor(t['token_level_rewards'])
  for a,k in zip(check,['advantages','returns']):a[i]=torch.tensor(t[k],dtype=a.dtype)
 return dict(token_level_rewards=tlr,outcome_rewards=torch.tensor(np.array(obj['outcome_rewards'])),contribution_tensor=torch.tensor(obj['contribution_tensor'],dtype=torch.float32),eos_mask=m,index=np.array(obj['index'],dtype=object)),check
def match(x,y):
 return [torch.equal(a,b) and a.dtype==b.dtype and torch.equal(a.view(torch.uint8),b.view(torch.uint8)) for a,b in zip(x,y)]
def bench(kw,check):
 m=kw['eos_mask']
 T=int(torch.where(m.any(dim=0))[0][-1])+1
 scans=(m[:,1:].ne(0)&m[:,:-1].eq(0)).sum(1)+m[:,0].ne(0)
 stats=dict(threads=torch.get_num_threads(),torch=torch.__version__,rows=len(m),width=m.size(1),max_end=T,
  generation=int(m.sum()),second_loop_visits=int((m.argmax(1)[scans>1]+1).sum()),rounds=int(scans.sum()),
  positive_contributions=int((kw['contribution_tensor']!=0).sum()),source_sha256=sha(source(ref).encode()),fast_sha256=sha(source(fast).encode()))
 small={k:v[:8,:256] if torch.is_tensor(v) and v.ndim==2 else v[:8] for k,v in kw.items()}
 for f in (ref,fast):f(**small)
 print('begin',stats,flush=True)
 for dtype in [torch.float32,torch.float64]:
  tmp=dict(kw,outcome_rewards=kw['outcome_rewards'].to(dtype))
  trial=fast(**tmp)
  result=[]
  for a,b in zip(trial,check):
   diff=(a-b).abs()
   result.append(dict(max_abs=diff.max().item(),nonzero=int(diff.ne(0).sum()),on_mask=int((diff.ne(0)&m.bool()).sum()),rows=diff.ne(0).any(1).nonzero().flatten().tolist()))
  stats[str(dtype)]=result
  print(dtype,[(v['max_abs'],v['nonzero'],len(v['rows'])) for v in result],match(trial,check),flush=True)
 assert all(match(trial,check))
 del trial
 from trim_cw import crop
 start=time.perf_counter();z=crop(**kw);stats['crop_s']=time.perf_counter()-start
 stats['crop_equal']=[torch.equal(a,b) for a,b in zip(z,check)]
 stats['crop_byte_equal']=match(z,check)
 print('crop',stats['crop_s'],stats['crop_equal'],stats['crop_byte_equal'],flush=True)
 del z
 start=time.perf_counter();x=ref(**kw);stats['reference_s']=time.perf_counter()-start
 stats['reference_vs_archive']=match(x,check)
 stats['reference_equal_archive']=[torch.equal(a,b) for a,b in zip(x,check)]
 print('ref',stats['reference_s'],stats['reference_vs_archive'],flush=True)
 timings=[]
 for _ in range(3):
  start=time.perf_counter();y=fast(**kw);timings.append(time.perf_counter()-start)
  stats['fast_vs_reference']=match(x,y)
  stats['torch_equal']=[torch.equal(a,b) for a,b in zip(x,y)]
  assert all(stats['fast_vs_reference'])
  del y
 stats.update(fast_s=timings,fast_median_s=statistics.median(timings),speedup=stats['reference_s']/statistics.median(timings))
 stats['output_sha256']=[sha(a.numpy().tobytes()) for a in x]
 assert all(stats['reference_vs_archive'])
 print(stats,flush=True)
 (out/'BENCH.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':
 print('starting',flush=True)
 bench(*prepare())
