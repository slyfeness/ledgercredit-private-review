"""CPU-only. Exercise the two staged adapters together without editing the running cluster copy."""
from pathlib import Path
from types import SimpleNamespace
import sys,os,ast,hashlib,json
from unittest.mock import patch
import torch
from verl import DataProto
from omegaconf import OmegaConf
from gi_loss import terms
import gi_adapter
root=Path.cwd()
stage=root/'staging/master_plan_v1'
folder=stage/'code'
actor=root/'work/CW-GRPO/verl/workers/actor/dp_actor.py'
if (root/'code/gi_adapter.py').exists():
    source=actor.read_text()
    exec(compile((root/'code/gi_adapter.py').read_text(),'gi_adapter.py','exec'),vars(gi_adapter))
else:
    files={}
    read=Path.read_text
    def read_overlay(path,*a,**k):
        if path in files:return files[path]
        return read(path,*a,**k)
    with patch.object(Path,'read_text',read_overlay), patch.object(Path,'write_text',lambda p,s:len(s)):
        for name,key in [('install_eg','changes'),('gi_plan','patch')]:
            if name=='install_eg' and (root/'code/eg_outcome.py').exists():continue
            g={}
            try:exec(compile((folder/(name+'.py')).read_text(),name,'exec'),g)
            except SystemExit as exc:assert exc.code in (0,None)
            files.update(g[key])
        source=files[actor]
        exec(compile(files[root/'code/gi_adapter.py'],'gi_adapter.py','exec'),vars(gi_adapter))
torch.set_num_threads(1)
torch.manual_seed(42)
from collections import defaultdict
from unittest.mock import patch
f=next(n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef) and n.name=='update_policy')
f.decorator_list=[]
scope=dict(DataProto=DataProto,os=os,torch=torch,get_device_id=lambda:'cpu',
           append_to_dict=lambda m,d:[m.setdefault(k,[]).append(v) for k,v in d.items()])
exec(compile(ast.Module([f],type_ignores=[]),str(actor),'exec'),scope)
os.environ.update(GO2_MODE='GiGPO',GO2_FAST_PROFILE='master-v1/cpu',GO2_CASE=str(stage/'test-tmp'))
cfg=OmegaConf.load(stage/'GI_RESOLVED_CPU.yaml').actor_rollout_ref.actor
cfg.ppo_mini_batch_size=128
cfg.entropy_coeff=.002
assert cfg.ppo_epochs==1
res=[]
for n in (33,58,66,67,128):
    mask=(torch.arange(25)[None,:]<torch.randint(1,26,(n,1))).double()
    old=torch.randn_like(mask)*.05
    ref=torch.randn_like(mask)*.06
    adv=torch.randn_like(mask)
    x=torch.randn(n,25,6,dtype=torch.double)
    w=torch.nn.Parameter(torch.randn(6,1,dtype=torch.double)*.02)
    ids=torch.arange(n)[:,None].expand(n,25)
    batch=DataProto.from_dict(tensors=dict(input_ids=ids,responses=ids,attention_mask=mask,
          response_mask=mask,position_ids=ids,old_log_probs=old,ref_log_prob=ref,advantages=adv),
          meta_info=dict(temperature=1.))
    def forward(model_inputs,temperature,calculate_entropy):
        y=(x[model_inputs["input_ids"][:,0]]@w).squeeze(-1)
        return -y.exp()*y,y
    out=[]
    def capture():
        out.append(w.grad.clone())
        return w.grad.norm()
    model=SimpleNamespace(config=cfg,actor_module=torch.nn.Identity(),scaler=None,
        actor_optimizer=SimpleNamespace(zero_grad=lambda:setattr(w,'grad',None)),_optimizer_step=capture,_forward_micro_batch=forward)
    with patch('torch.distributed.get_rank',return_value=0):
        scope['update_policy'](model,batch)
    assert len(out)==1
    for k in range(0,n,16):
        sl=slice(k,k+16)
        z=(x[sl]@w).squeeze(-1)
        loss=terms(z,old[sl],adv[sl],mask[sl],ref[sl],cfg,-z.exp()*z)[0]/((n+15)//16)
        loss.backward()
    delta=float((out[0]-w.grad).norm()/w.grad.norm())
    torch.testing.assert_close(out[0],w.grad,atol=1e-12,rtol=1e-12)
    res.append(dict(rows=n,groups=(n+15)//16,grad_relative_error=delta))
print(res)
(stage/'ACTOR_CPU.json').write_text(json.dumps(dict(actor_sha=hashlib.sha256(source.encode()).hexdigest(),results=res),indent=2)+'\n')
