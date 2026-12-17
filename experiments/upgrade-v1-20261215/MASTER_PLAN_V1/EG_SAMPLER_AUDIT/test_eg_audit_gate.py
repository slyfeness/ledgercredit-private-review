"""Verify the old probabilities, sampled probabilities and mask are untouched by diagnostic cleanup."""
import json,numpy as np,os,torch
from types import SimpleNamespace as Box
from pathlib import Path
from tempfile import TemporaryDirectory
import gate
import eg_sampling_shadow as shadow
class Tok:
    def decode(self,*args,**kwargs):return ''
m=torch.tensor([[1,1,0,1,1]],dtype=torch.long)
tokens=torch.tensor([[1,1,20,1,2]])
raw=torch.tensor([[-1.,-1.,0.,-1.,-1.]])
samp=torch.tensor([[-1.,-2.,0.,-1.,-.7]])
audit=[dict(request_id='unit',rounds=[dict(offset=0,sampled=2),dict(offset=3,sampled=2)],tool_segments=[dict(end=3)])]
conf=Box(algorithm=Box(adv_estimator="eg-grpo"),actor_rollout_ref=Box(rollout=Box(temperature=1.,presence_penalty=1.1,top_k=20,top_p=.95)))
with TemporaryDirectory() as td:
 os.environ.update(GO2_CASE=td,GO2_MODE='EG-GRPO',GO2_RMPAD_NOW='1')
 for expect in (True,False):
  data=dict(responses=tokens,response_mask=m,old_log_probs=raw,sampled_inference_log_probs=samp)
  orig={k:v.clone() for k,v in data.items()}
  batch=Box(batch=data,non_tensor_batch={'sampled_rollout_audit':np.array(audit,dtype=object)})
  shadow.attach_turns(batch,conf)
  data['eg_check_logp']=samp.clone() if expect else raw.clone()
  try:
   gate.check(batch,Tok(),1)
   assert expect
  except FloatingPointError:
   assert not expect
  report=json.loads((Path(td)/'delta-1.json').read_text())
  assert report['accepted']==expect and report['raw_accepted']==False
  assert report['eg_comparison']['seen']['n']==1
  assert set(data)==set(orig) and all(torch.equal(v,orig[k]) for k,v in data.items())
 print('Audit-only values: accept and reject paths verified. Inputs unchanged.')
