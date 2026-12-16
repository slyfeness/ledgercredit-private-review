"""Sequence-row tiling for the native per-token softmax when its scratch tensor does not fit."""
import os

import torch
from torch.utils.checkpoint import checkpoint


def token_scores(logits, responses, *, calculate_entropy, logprob, entropy):
    block=int(os.environ.get("GO2_LOGIT_CHUNK_ROWS","0"))
    if not block:
        scores=logprob(logits,responses)
        result_entropy=entropy(logits) if calculate_entropy else None
        return result_entropy,scores
    chunks=logits.split(block,dim=1)
    labels=responses.split(block,dim=1)
    need_grad=torch.is_grad_enabled() and logits.requires_grad
    if need_grad:
        scores=[checkpoint(logprob,part,target,use_reentrant=False) for part,target in zip(chunks,labels,strict=True)]
    else:
        scores=[logprob(part,target) for part,target in zip(chunks,labels,strict=True)]
    result_entropy=torch.cat([entropy(part) for part in chunks],dim=1) if calculate_entropy else None
    return result_entropy,torch.cat(scores,dim=1)
