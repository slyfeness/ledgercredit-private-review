"""Compare a crop-only wrapper with the reference output already verified on the full archive."""
import torch
from verl.trainer.ppo.core_algos import compute_cw_grpo_advantage as ref
def crop(**kw):
 m=kw['eos_mask']
 t=int(torch.where(m.any(dim=0))[0][-1])+1
 args={k:v[:,:t] if torch.is_tensor(v) and v.ndim==2 else v for k,v in kw.items()}
 return tuple(torch.nn.functional.pad(x,(0,m.size(1)-t)) for x in ref(**args))
