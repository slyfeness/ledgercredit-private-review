"""Qwen3.5 output projection adapter. No state_dict key or parameter change."""
import os
from contextvars import ContextVar
from contextlib import contextmanager
from types import MethodType
import torch
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint
_request=ContextVar("row_targets",default=None)

@contextmanager
def score_rows(labels,temperature,logprob,entropy):
    request=_request.set((labels,temperature,logprob,entropy))
    try:
        yield
    finally:
        _request.reset(request)

def _project(self,x):
    spec=_request.get()
    if spec is None:
        return F.linear(x,self.weight,self.bias)
    labels,temp,logprob,entropy=spec
    rows=int(os.environ.get("GO2_LOGIT_CHUNK_ROWS","4096"))
    assert x.ndim==3 and x.shape[0]==1 and labels.shape==(x.shape[1],) and rows>0
    def compute_part(h,w,y):
        logits=F.linear(h,w)
        if not torch.is_grad_enabled() and os.environ.get("GO2_MODE") == "EG-GRPO":
            from eg_sampling_shadow import observe_logits
            observe_logits(logits,y)
        logits.div_(temp)
        lp=logprob(logits,y,inplace_backward=False)
        if entropy is None:
            return lp.unsqueeze(-1)
        # The entropy is diagnostic only if its coefficient is zero.
        e=entropy(logits)
        return torch.stack([lp,e],dim=-1)
    pieces=[]
    for h,y in zip(x.split(rows,1),labels.unsqueeze(0).split(rows,1),strict=True):
        if torch.is_grad_enabled():
            z=checkpoint(compute_part,h,self.weight,y,use_reentrant=False,preserve_rng_state=False)
        else:
            z=compute_part(h,self.weight,y)
        pieces.append(z)
    return torch.cat(pieces,dim=1)

def install_head(module):
    from cw_adv_phases import worker_transfers
    worker_transfers()
    head=module.lm_head
    assert type(head) is torch.nn.Linear and head.bias is None
    head.forward=MethodType(_project,head)
