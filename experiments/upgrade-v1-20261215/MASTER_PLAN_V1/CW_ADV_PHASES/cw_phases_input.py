"""Read private, saved D tensors only. Never send requests, change rewards, or start training."""
import os,sys,torch,numpy as np,time,json,hashlib,ast
from pathlib import Path
from verl.trainer.ppo import ray_trainer as rt
from verl import DataProto
from bench_cw import match,ref,fast
from judge_counts import new as case, read
from tensordict import TensorDict
from unittest.mock import patch
from time import perf_counter as now
dest=Path(os.environ['OUT'])
cfg=__import__('yaml').safe_load((case/'RESOLVED_CONFIG.yaml').read_text())
gamma=cfg['algorithm']['gamma']
assert gamma==100 and cfg['algorithm']['norm_adv_by_std_in_grpo']
def mask_from(m):
 f=Path(rt.__file__).parents[2]/'workers/rollout/sglang_rollout/utils.py'
 fn=next(n for n in ast.parse(f.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name=='get_round_last_token_mask')
 ns={'torch':torch}
 exec(compile(ast.Module([fn],type_ignores=[]),str(f),'exec'),ns)
 return ns[fn.name](m)
def data(step):
 check=None
 if step==1:
  obj=json.loads((case/'cw-advantage-input.json').read_bytes())
  m=torch.tensor(obj['eos_mask'],dtype=torch.long)
  code=torch.tensor(obj['contribution_tensor'],dtype=torch.float32)
  y=np.array(obj['outcome_rewards'])
  uid=np.array(obj['index'],dtype=object)
  scores=torch.empty_like(code)
  ends=torch.zeros_like(m,dtype=torch.bool)
  check=[torch.empty_like(m,dtype=torch.float64) for _ in range(2)]
  jr=[]
  for i in range(len(m)):
   row=json.loads((case/('trajectory-%03d.json'%(i+1))).read_bytes())['rows'][0]
   assert row['batch_row']==i and row['uid']==uid[i]
   t=row['tensors']
   assert t['response_mask']==obj['eos_mask'][i]
   scores[i]=torch.tensor(t['token_level_rewards'])
   ends[i]=torch.tensor(t['round_last_token_mask'],dtype=torch.bool)
   jr.append(row['judge_results'])
   for a,k in zip(check,['advantages','returns']):a[i]=torch.tensor(t[k],dtype=a.dtype)
  assert torch.equal(ends,mask_from(m))
 else:
  kw=torch.load(case/'cw-advantage-step2.pt',map_location='cpu',weights_only=True)
  m=kw['eos_mask'];code=kw['contribution_tensor'];y=kw['outcome_rewards'].numpy()
  scores=kw['token_level_rewards'];uid=np.array(kw['index'],dtype=object)
  ends=mask_from(m)
  events={(r['reward_batch_row'],r['round_index']):r['final_parsed'] for r in read(case/'judge-events.jsonl') if r['step']==step}
  jr=[]
  for i,n in enumerate(ends.sum(1).tolist()):
   jr.append([events[i,j] if y[i]>0 else {'retrieval_reward':0,'thinking_reward':0,'reason':''} for j in range(n)])
 assert m.shape==(128,65536)
 a=np.empty(len(m),dtype=object)
 for i,r in enumerate(jr):a[i]=r
 batch=DataProto(batch=TensorDict(dict(token_level_rewards=scores,response_mask=m,round_last_token_mask=ends),batch_size=[128]),non_tensor_batch=dict(answer_reward=y,uid=uid,judge_results=a))
 return batch,code,check
def run(batch):
 return rt.compute_advantage(batch,adv_estimator=rt.AdvantageEstimator.CW_GRPO,gamma=gamma,norm_adv_by_std_in_grpo=True)
def digest(x):
 return hashlib.sha256(x.detach().contiguous().numpy().tobytes()).hexdigest()
def bench(step):
 b,c,check=data(step)
 tm={}; saved={}; start=now()
 orig=rt.extract_judge_reward_tensor
 def extract(jr,key,mask):
  t=now();value=orig(jr,key,mask);tm[key]=now()-t;saved[key]=value
  print('extract',step,key,tm[key],flush=True)
  return value
 def estimator(**kw):
  saved['kw']=kw
  t=now();tm['build']=t-start
  ret=fast(**kw)
  tm['fast_fn']=now()-t
  tm['write_start']=now()
  return ret
 with patch.object(rt,'extract_judge_reward_tensor',extract),patch.object(rt.core_algos,'get_adv_estimator_fn',lambda key:estimator):
  start=now();run(b);tm['writeback']=now()-tm.pop('write_start')
 kw=saved.pop('kw')
 assert all(match([c],[kw['contribution_tensor']]))
 compare=[b.batch[k] for k in ('advantages','returns')]
 if check:assert all(match(check,compare))
 print('matching contribution',step,tm,flush=True)
 start=now();orig_result=ref(**kw);tm['original_fn']=now()-start
 assert all(match(orig_result,compare))
 stats=dict(step=step,seconds=tm,threads=torch.get_num_threads(),devices={k:str(v.device) for k,v in kw.items() if torch.is_tensor(v)},matches_archive=True,original_vs_fast=match(orig_result,compare),mask_positions=int(b.batch['round_last_token_mask'].sum()),hashes={k:digest(t) for k,t in dict(saved,contribution=kw['contribution_tensor'],advantages=compare[0],returns=compare[1]).items()})
 print('verified',step,tm,flush=True)
 (dest/f'ORIGINAL_{step}.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':
 for step in [2,1]:bench(step)
