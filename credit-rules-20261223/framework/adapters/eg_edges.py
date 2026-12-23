"""Eligibility at the EG adapter boundary. Keep the original 18 protected units untouched."""
from collections import Counter
import torch
import torch.distributed as dist

def failure(metrics):
    for group in metrics.values():
        if not isinstance(group,list):continue
        for m in group:
            if isinstance(m,dict):
                err=m.get("error") or m.get("api_request_error")
                if err or m.get("status") in ("failed","error","timeout"):
                    s=str(err or m.get("status")).lower()
                    return "timeout" if "timeout" in s or "timed out" in s else "tool_failure"
    return None

def apply_reward(batch):
    rows=batch.non_tensor_batch["eg_annotation"]
    mask=batch.batch["response_mask"].bool()
    tensor=torch.zeros_like(mask,dtype=torch.float32)
    for i,a in enumerate(rows):
        if a.get("exclusion"):continue
        tensor[i,torch.where(mask[i])[0][-1]]=a['outcome']
    return tensor,{}

def singleton(row):
    # A group of one. Preserve the exact recipe's step pools by using its function
    # with an isolated z hook. No other observations enter any tier.
    from types import FunctionType
    from verl.trainer.ppo.eg_recipe import score,z
    started=False
    def single(x,xs):
        nonlocal started
        if not started:
            assert len(xs)==1
            started=True
            return x/(1+1e-6)
        return z(x,xs) if len(xs)>1 else 0.
    isolated=FunctionType(score.__code__,dict(score.__globals__,z=single),argdefs=score.__defaults__)
    return isolated([row])[0]

def evaluate(rows):
    from verl.trainer.ppo.eg_recipe import score
    keep=[i for i,r in enumerate(rows) if not r.get("exclusion")]
    count=Counter(rows[i]['qid'] for i in keep)
    normal=[i for i in keep if count[rows[i]['qid']]>1]
    values=[None]*len(rows)
    for i,obj in zip(normal,score([rows[i] for i in normal]),strict=True):values[i]=obj
    for i in keep:
        if count[rows[i]['qid']]==1:values[i]=singleton(rows[i])
    return values

def apply_edge(batch):
    rows=batch.non_tensor_batch['eg_annotation']
    if not any(a.get("exclusion") for a in rows):
        from verl.trainer.ppo.eg_recipe import apply
        return apply(batch)
    assert all(a["qid"]==q for a,q in zip(rows,batch.non_tensor_batch["uid"],strict=True))
    mask=batch.batch["response_mask"].clone()
    adv=torch.zeros_like(mask,dtype=torch.float32)
    for i,item in enumerate(evaluate(rows)):
        if item is None:
            mask[i].zero_()
            continue
        valid=mask[i].bool()
        starts=valid & ~torch.cat((valid.new_zeros(1),valid[:-1]))
        assert int(starts.sum())==len(item['advantages'])
        adv[i,valid]=adv.new_tensor(item['advantages'])[starts.long().cumsum(0)[valid]-1]
    batch.batch["response_mask"]=mask
    batch.batch["advantages"]=adv
    batch.batch["returns"]=adv.clone()
    return batch

def _elapsed(fn):
    import time,os,json
    from functools import wraps
    @wraps(fn)
    def wrapper(batch):
        start=time.perf_counter()
        result=fn(batch)
        sec=time.perf_counter()-start
        if os.getenv('GO2_FAST_PROFILE','').startswith('master-v1/bench/'):
            with open(os.path.join(os.environ['GO2_CASE'],'eg-phases.jsonl'),'a') as f:
                f.write(json.dumps(dict(phase=fn.__name__,seconds=sec))+'\n')
        return result
    return wrapper

apply_reward=_elapsed(apply_reward)
apply_edge=_elapsed(apply_edge)

def local_scale(mask,device):
    n=mask.bool().any(dim=1).sum().to(device)
    world=1
    if dist.is_initialized():
        world=dist.get_world_size()
        dist.all_reduce(n)
    return world/int(n) if int(n) else 0.
