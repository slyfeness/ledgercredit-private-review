"""Record SHA256 of the actual TP1 draft parameters without serializing weights."""
import json,os,hashlib,time
from pathlib import Path
import torch

def inspect_parameters(scheduler,phase):
    verify=scheduler.draft_worker
    if verify is None:return
    rank=os.getpid()
    dst=Path(os.environ['GO2_CASE'])/('draft-'+str(rank)+'.jsonl')
    try:
        net=verify.draft_worker.draft_runner.model
        target=scheduler.tp_worker.model_runner.model
        de,dh=net.get_embed_and_head()
        te,th=target.get_embed_and_head()
        def meta(t):
            v=t.detach().cpu().contiguous()
            return dict(shape=list(v.shape),dtype=str(v.dtype),sha256=hashlib.sha256(v.view(torch.uint8).numpy()).hexdigest(),norm=float(v.float().norm()))
        shared={'embed':de.data_ptr()==te.data_ptr(),'head':dh.data_ptr()==th.data_ptr()}
        rec=dict(phase=phase,worker=type(verify).__name__,draft=type(net).__name__,target=type(target).__name__,
                 shared=shared,embed_slice=meta(de[:32]),head_slice=meta(dh[:32]),
                 tensors={k:meta(v) for k,v in net.named_parameters() if 'embed_tokens' not in k and 'lm_head' not in k},
                 updates=getattr(scheduler,'_probe_updates',0))
    except Exception as e:
        rec=dict(error=str(e),phase=phase)
    with dst.open('a') as f:f.write(json.dumps(rec)+'\n')

def actor_names(actor,params):
    keys=list(params.keys())
    a=actor.actor_module_fsdp
    orig=getattr(a,'_fsdp_wrapped_module',a)
    summary=dict(rank=torch.distributed.get_rank(),actor=type(orig).__name__,n=len(keys),
                 names=[k for k in keys if 'mtp' in k.lower()],embed=[k for k in keys if 'embed_tokens' in k or 'lm_head' in k])
    with (Path(os.environ['GO2_CASE'])/('actor-'+str(summary['rank'])+'.jsonl')).open('a') as f:f.write(json.dumps(summary)+'\n')
