"""Fingerprint worker state for the checkpoint smoke batch."""
import hashlib
import json
import os
from pathlib import Path

import torch

def fingerprint(t):
    p=t.detach().reshape(-1)
    stride=max(1,p.numel()//4096)
    v=p[::stride][:4096].float().cpu()
    return {"shape":list(t.shape),"dtype":str(t.dtype),"hash":hashlib.sha256(v.numpy().tobytes()).hexdigest(),
            "sum":float(v.double().sum())}

def snapshot(worker,phase):
    optimizer=worker.actor_optimizer
    groups=[{
        "lr":g["lr"],"betas":g["betas"],"eps":g["eps"],"weight_decay":g["weight_decay"],
        "fused":g.get("fused"), "foreach":g.get("foreach"),
    } for g in optimizer.param_groups]
    state=[]
    for g in optimizer.param_groups:
        for p in g["params"]:
            values=optimizer.state.get(p,{})
            row={key:fingerprint(value) if isinstance(value,torch.Tensor) else value
                 for key,value in values.items()}
            row["param"]=fingerprint(p)
            state.append(row)
    rank=torch.distributed.get_rank()
    path=Path(os.environ["GO2_CASE"])/f"state-{rank}.jsonl"
    with path.open("a") as f:
        f.write(json.dumps({"phase":phase,"groups":groups,"state":state,
                            "scheduler":worker.actor_lr_scheduler.state_dict()},default=str)+"\n")
