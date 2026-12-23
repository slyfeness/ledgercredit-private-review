"""Verify that every effective token keeps its text position throughout the rollout batch."""
import torch
def verify(data):
    ids=data["input_ids"]
    attention=data["attention_mask"]
    position=data["position_ids"]
    rows=0
    count=0
    for keep, actual in zip(attention.split(8),position.split(8),strict=True):
        keep=keep.bool()
        expected=keep.cumsum(dim=-1)-1
        if actual.ndim==3:
            correct=(actual==expected[:,None,:]).all(dim=1)
        else:
            correct=actual==expected
        wrong=(keep & ~correct).sum().item()
        if wrong:
            raise ValueError(f"GO2_NUMERIC_STOP position alignment failed for {wrong} valid tokens")
        rows+=len(keep)
        count+=int(keep.sum())
    assert attention.shape==ids.shape and rows>0 and count>0
    return {"rows":rows,"valid_tokens":count,"misaligned_tokens":0}
