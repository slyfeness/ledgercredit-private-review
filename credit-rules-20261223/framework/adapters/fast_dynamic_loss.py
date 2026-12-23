"""Test whether changing microbatch grouping preserves stock token-mean PPO."""
import json
from pathlib import Path
import torch
from omegaconf import OmegaConf
from verl.trainer.ppo.core_algos import compute_policy_loss_vanilla

# Fixed fixture with two different generation lengths and PPO ratios safely inside the clip range.
current=torch.tensor([[-1.05,-1.12,-1.14,-1.03,-1.02],[-1.01,-1.08,-1.04,-1.16,-1.07]],
                     dtype=torch.float64,requires_grad=True)
old=torch.full_like(current,-1.0)
adv=torch.tensor([[.75]*5,[-.45]*5],dtype=torch.float64)
mask=torch.tensor([[1,1,0,0,0],[1,1,1,1,1]],dtype=torch.float64)
config=OmegaConf.create({"clip_ratio":.2,"clip_ratio_low":.2,"clip_ratio_high":.2,"clip_ratio_c":3.0})
loss=lambda l,o,a,m:compute_policy_loss_vanilla(o,l,a,m,"token-mean",config=config)[0]
single=0.5*sum(loss(current[i:i+1],old[i:i+1],adv[i:i+1],mask[i:i+1]) for i in range(len(current)))
packed=loss(current,old,adv,mask)
first=torch.autograd.grad(single,current,retain_graph=True)[0]
second=torch.autograd.grad(packed,current)[0]
out={"generated_per_sample":[2,5],"fixed_microbatch_1_loss":single.item(),"stock_dynamic_loss":packed.item(),
     "fixed_grad_norm":first.norm().item(),"stock_dynamic_grad_norm":second.norm().item(),
     "maximum_gradient_delta":(first-second).abs().max().item(),
     "same_objective":torch.allclose(first,second,rtol=1e-12,atol=1e-12)}
assert not out["same_objective"]
Path("proof/FAST_DYNAMIC_LOSS.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out))
