"""Paired, no-update check of the projection, masked PPO loss, and gradients."""
import json
import math
import os
from pathlib import Path
import time

import torch
from torch import nn
from torch.nn import functional as F
from streamed_lm_head import token_scores

torch.manual_seed(20261216)
torch.set_num_threads(2)
rows,hidden_size,vocab=193,96,248320
source_hidden=torch.randn(rows,hidden_size)
source_weight=torch.randn(vocab,hidden_size)*0.09
targets=torch.randint(vocab,(rows,))
mask=((torch.arange(rows)>=19)&(torch.arange(rows)%9!=0)).float()
advantages=torch.linspace(-1.7,1.7,rows)
temp=.8

def logprob(logits,labels):
    return F.log_softmax(logits.float(),dim=-1).gather(-1,labels[:,None]).squeeze(-1)

def entropy(logits):
    lp=F.log_softmax(logits.float(),dim=-1)
    return -(lp.exp()*lp).sum(-1)

class Head(nn.Linear):
    sizes=None
    def forward(self,hidden):
        if self.sizes is not None:
            self.sizes.append(hidden.shape[0])
        return super().forward(hidden)

def model(dtype):
    head=Head(hidden_size,vocab,bias=False,dtype=dtype)
    with torch.no_grad():
        head.weight.copy_(source_weight)
    return head,source_hidden.to(dtype).detach().requires_grad_()

def measure(dtype, tiling, old, ref, record_entropy):
    head,hidden=model(dtype)
    head.sizes=[]
    start=time.perf_counter()
    if tiling:
        scores=token_scores(head,hidden,targets,temperature=temp,rows=tiling,logprob=logprob,
                            entropy=entropy if record_entropy else None)
    else:
        logits=head(hidden)/temp
        scores=(logprob(logits,targets),entropy(logits)) if record_entropy else (logprob(logits,targets),)
    lp=scores[0]
    ratio=(lp-old).exp()
    policy=torch.minimum(ratio*advantages,ratio.clamp(.8,1.2)*advantages)
    log_ratio=(ref-lp).clamp(-20,20)
    kl=(log_ratio.exp()-log_ratio-1).clamp(-10,10)
    loss=((-policy+.001*kl)*mask).sum()/mask.sum()
    loss.backward()
    grad=torch.cat([hidden.grad.float().flatten(),head.weight.grad.float().flatten()])
    return {"loss":float(loss.detach()),"grad":grad,"grad_norm":float(grad.norm()),
            "logprob":lp.detach(),"entropy":scores[1].detach() if record_entropy else None,
            "projection_row_counts":head.sizes,"seconds":time.perf_counter()-start}

def rel(a,b):
    return abs(a-b)/max(abs(b),1e-12)

def compare(a,b):
    delta=(a["logprob"]-b["logprob"]).abs()[mask.bool()]
    cross=left=right=0.0
    for ga,gb in zip(a["grad"].split(1_000_000),b["grad"].split(1_000_000),strict=True):
        da,db=ga.double(),gb.double()
        cross+=float(torch.dot(da,db))
        left+=float(torch.dot(da,da))
        right+=float(torch.dot(db,db))
    cosine=cross/math.sqrt(left*right)
    return {"selected_targets":len(delta),"logprob_mean":float(delta.mean()),"logprob_p95":float(delta.quantile(.95)),
            "logprob_max":float(delta.max()), "loss_relative_diff":rel(a["loss"],b["loss"]),
            "grad_norm_relative_diff":rel(a["grad_norm"],b["grad_norm"]),
            "grad_cos":cosine,
            "entropy_max_abs":float((a["entropy"]-b["entropy"]).abs().max())}

out={}
for dtype in (torch.float32,torch.bfloat16):
    head,hidden=model(dtype)
    with torch.no_grad():
        initial=logprob(head(hidden)/temp,targets)
        old=initial + torch.linspace(-.32,.27,rows)
        ref=initial + torch.linspace(.12,-.17,rows)
    dense=measure(dtype,0,old,ref,True)
    tiled=measure(dtype,29,old,ref,True)
    out[str(dtype)]={"dense":{k:v for k,v in dense.items() if k not in ("grad","logprob","entropy")},
                     "tiled":{k:v for k,v in tiled.items() if k not in ("grad","logprob","entropy")},
                     "comparison":compare(tiled,dense)}
output={"origin":"deterministic synthetic hidden states, no optimizer step and no training integration",
        "shape":[rows,hidden_size,vocab],"temperature":temp,"tile_rows":29,
        "algorithm_for_fixture":"masked PPO symmetric clip 0.2, low-var KL 0.001, token mean",
        "full_bfloat16_projection_mib":rows*vocab*2/1024**2,
        "block_bfloat16_projection_mib":29*vocab*2/1024**2,
        "production_projection_at_65536_tokens_gib":65536*vocab*2/1024**3,
        "production_projection_at_256_tile_gib":256*vocab*2/1024**3,
        "results":out}
root=Path(os.environ["j"])
(root/"proof/STREAMED_LOGIT_CPU.json").write_text(json.dumps(output,indent=2)+"\n")
print(json.dumps(output))
