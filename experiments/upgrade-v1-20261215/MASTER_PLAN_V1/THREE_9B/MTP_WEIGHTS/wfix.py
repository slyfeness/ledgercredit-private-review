"""TP1 Qwen3.5 MTP. Keep a verified immutable host copy separate from the actor.
No shared layer, sampling, reward or training parameter is modified.
"""
import hashlib, json, time, os
from pathlib import Path
import torch
from waudit import inspect_parameters

def params(scheduler):
    worker=scheduler.draft_worker
    layer=worker.draft_worker.draft_runner.model
    assert type(layer).__name__=='Qwen3_5ForCausalLMMTP'
    te,th=scheduler.tp_worker.model_runner.model.get_embed_and_head()
    shared={te.data_ptr(),th.data_ptr()}
    return {k:v for k,v in layer.named_parameters() if v.data_ptr() not in shared}

def sha(v):
    return hashlib.sha256(v.detach().cpu().contiguous().view(torch.uint8).numpy()).hexdigest()

@torch.no_grad()
def save_draft(s):
    disk=json.loads((Path(__file__).parent/'disk.json').read_bytes())['checkpoint']
    s._orig_mtp={k:v.detach().to(device='cpu',copy=True) for k,v in params(s).items()}
    assert s._orig_mtp.keys()==disk.keys() and len(disk)==12
    assert all(sha(v)==disk[k]['sha256'] for k,v in s._orig_mtp.items())
    inspect_parameters(s,'loaded')

@torch.no_grad()
def restore_draft(s):
    inspect_parameters(s,'before_restore')
    live=params(s)
    assert live.keys()==s._orig_mtp.keys()
    torch.cuda.synchronize()
    t=time.perf_counter()
    for k,v in live.items():
        buf=s._orig_mtp[k]
        assert v.shape==buf.shape and v.dtype==buf.dtype
        v.copy_(buf)
    torch.cuda.synchronize()
    elapsed=time.perf_counter()-t
    with (Path(os.environ['GO2_CASE'])/('restore-'+str(os.getpid())+'.jsonl')).open('a') as handle:
        handle.write(json.dumps({'seconds':elapsed,'size':sum(v.numel()*v.element_size() for v in live.values())})+'\n')
    check_draft(s,'restored')

def check_draft(s,phase):
    live=params(s)
    assert live.keys()==s._orig_mtp.keys()
    assert all(torch.equal(v.detach().cpu(),s._orig_mtp[k]) for k,v in live.items())
    inspect_parameters(s,phase)
