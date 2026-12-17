"""Isolated prototype: project at most a block of token rows at any one time."""
import torch
from torch.utils.checkpoint import checkpoint

def token_scores(head, hidden, targets, *, temperature, rows, logprob, entropy=None):
    if hidden.ndim != 2 or targets.shape != (hidden.shape[0],) or rows < 1:
        raise ValueError("Expected a single sequence of hidden rows and aligned target IDs")
    def projected(block, labels):
        logits=head(block)/temperature
        scores=logprob(logits,labels)
        return (scores,entropy(logits)) if entropy is not None else (scores,)

    out=[]
    for block, labels in zip(hidden.split(rows), targets.split(rows), strict=True):
        values=(checkpoint(projected, block, labels, use_reentrant=False, preserve_rng_state=False)
                if torch.is_grad_enabled() else projected(block,labels))
        out.append(values)
    return tuple(torch.cat(parts) for parts in zip(*out,strict=True))
