"""Read-only measurement for GiGPO. No parameter or optimizer update in preflight."""
import json,os
from pathlib import Path
import torch

def record(a,b,mask,phase):
    mask=mask.bool()
    delta=(a.detach()[mask].double()-b.detach()[mask].double()).abs()
    value=dict(tokens=delta.numel(),nonzero=int(torch.count_nonzero(delta)),
               sum_abs=delta.sum().item(),maximum=delta.max().item() if delta.numel() else 0.,
               sum_abs_ratio=(torch.expm1(a.detach()[mask].double()-b.detach()[mask].double())).abs().sum().item())
    p=Path(os.environ["GO2_CASE"])/f"{phase}-{torch.distributed.get_rank()}.jsonl"
    with p.open("a") as out:out.write(json.dumps(value,allow_nan=False)+"\n")

@torch.no_grad()
def compare(actor,mb,temp,old):
    model=actor.actor_module
    mode=model.training
    try:
        model.train()
        _,current=actor._forward_micro_batch(mb,temperature=temp,calculate_entropy=False)
        n=current.shape[-1]
        record(current,old,mb["attention_mask"][:,-n:],"eval-v-train-no-grad")
    finally:
        model.train(mode)
