from pathlib import Path
import json,torch,numpy as np
from omegaconf import OmegaConf
from verl import DataProto
from agent_system.multi_turn_rollout.utils import adjust_batch
from gi_adapter import weights,record_shape
from gi_loss import terms
from types import SimpleNamespace
torch.manual_seed(42)
np.random.seed(42)
torch.set_num_threads(1)
cfg=OmegaConf.load("cases/fast/master-v1/stop/gate/GiGPO-4B/attempt-2/RESOLVED_CONFIG.yaml")
a=cfg.actor_rollout_ref.actor
a.entropy_coeff=0.002
def run(n):
 dp=4
 obj=DataProto.from_dict(tensors={"input_ids":torch.arange(n)[:,None]})
 padded=adjust_batch(cfg,obj)
 actual=record_shape(n,len(padded),dp)
 rows=actual["per_rank"]
 ii=padded.batch["input_ids"].flatten().tolist()
 assert ii[:n]==list(range(n)) and len(set(ii[n:]))==len(ii[n:])
 assert all(k<n for k in ii[n:])
 for x,y,z in [(16,32,32),(1,1,1)]:
  a.ppo_micro_batch_size_per_gpu=x
  cfg.actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu=y
  cfg.actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu=z
  assert len(adjust_batch(cfg,obj))==(actual['upstream_rows'] if x==16 else actual['padded'])
 # actual method and fixed-denominator control, same lengths, local 128-row mini
 size=min(128,rows)
 h=torch.randn(size,27,8,dtype=torch.float64)
 w=torch.randn(8,1,dtype=torch.float64)*.05
 n_tok=torch.randint(1,28,(size,))
 mask=(torch.arange(27)[None,:]<n_tok[:,None]).double()
 old=torch.randn_like(mask)*.04
 ref=torch.randn_like(mask)*.02
 adv=torch.randn_like(mask)
 def replay(virt,fixed):
  param=w.clone().requires_grad_()
  total=0
  mul=weights(mask,128,fixed)
  for j in range(0,len(h),1 if virt else 16):
   sl=slice(j,j+(1 if virt else 16))
   y=(h[sl]@param).squeeze(-1)
   loss=terms(y,old[sl],adv[sl],mask[sl],ref[sl],a,-y.exp()*y)[0]
   loss=loss*(mul[j] if virt else 1/(8 if fixed else (size+15)//16))
   loss.backward()
   total+=loss.item()
  return total,param.grad.flatten()
 for fixed in (True,False):
  val,g=replay(False,fixed)
  out,f=replay(True,fixed)
  sim=torch.nn.functional.cosine_similarity(f,g,dim=0).item()
  torch.testing.assert_close(f,g,rtol=1e-12,atol=1e-12)
  assert abs(val-out)<1e-12
  actual["fixed" if fixed else "effect"]=dict(loss_true=val,loss_virtual=out,
        grad_cosine=sim,relative=float((g-f).norm()/g.norm()))
 return actual
r=[run(n) for n in (128,232,264,266,512,513)]
print([(x['padded'],x['per_rank'],x['group_counts'],x['effect']['relative']) for x in r])
Path('staging/master_plan_v1/GIGPO_EFFECT_CPU.json').write_text(json.dumps(r,indent=2)+'\n')
