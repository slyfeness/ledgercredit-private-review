"""CW driver only. Original CW math and native masks are untouched."""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
import json,os
from time import perf_counter as clock
import torch
state=ContextVar("cw_adv_profile",default=None)

def extract(results,key,mask):
    # torch.nonzero returns lexicographically ordered, row-major coordinates.
    reward=torch.zeros_like(mask,dtype=torch.float32)
    count=[0]*mask.shape[0]
    for i,j in mask.nonzero(as_tuple=False).tolist():
        reward[i,j]=results[i][count[i]][key]
        count[i]+=1
    return reward

def snapshot_cpu(value):
    if not torch.is_tensor(value) or value.device.type=="cpu":return value
    t=clock()
    copied=value.detach().cpu()
    s=state.get()
    if s is not None:
        s["gpu_to_cpu_s"]+=clock()-t
        s["gpu_to_cpu_bytes"]+=copied.numel()*copied.element_size()
    return copied

def call(fn,args,kw):
    s=state.get()
    if s is None:return fn(*args,**kw)
    t=clock()
    s["archive_s"]=t-s.pop("_archive")-s["gpu_to_cpu_s"]
    result=fn(*args,**kw)
    s["_done"]=clock()
    s["estimator_s"]=s["_done"]-t
    return result

def before_archive():
    s=state.get()
    if s is not None:s["_archive"]=clock()

def install(rt,outdir):
    if getattr(rt,"_cw_timed",False):return
    native_timer=rt.marked_timer
    native_extract=rt.extract_judge_reward_tensor
    native_adv=rt.compute_advantage
    @wraps(native_extract)
    def fill(judge_results,reward_key,round_last_token_mask):
        s=state.get()
        if s is None or round_last_token_mask.device.type!="cpu":
            return native_extract(judge_results,reward_key,round_last_token_mask)
        t=clock()
        result=extract(judge_results,reward_key,round_last_token_mask)
        s[reward_key+"_s"]=clock()-t
        return result

    @wraps(native_adv)
    def adv(data,*args,**kwargs):
        s=state.get()
        if s is None:return native_adv(data,*args,**kwargs)
        s["input_devices"]={k:str(data.batch[k].device) for k in
            ("round_last_token_mask","token_level_rewards","response_mask")}
        start=clock()
        res=native_adv(data,*args,**kwargs)
        end=clock()
        if "_done" in s:s["writeback_s"]=end-s.pop("_done")
        s["compute_advantage_s"]=end-start
        return res

    @contextmanager
    def timed(name,*args,**kw):
        if name!="adv" or os.environ.get("GO2_MODE")!="CW-GRPO" or not os.getenv("GO2_FAST_PROFILE","").startswith("master-v1/bench/"):
            with native_timer(name,*args,**kw) as handle:yield handle
            return
        s=dict(step=int(os.getenv("GO2_WIRE_JUDGE_STEP","0")),gpu_to_cpu_s=0.,gpu_to_cpu_bytes=0)
        marker=state.set(s)
        try:
            with native_timer(name,*args,**kw) as handle:
                start=clock()
                yield handle
                s["total_s"]=clock()-start
            if "estimator_s" in s:
                s["contribution_build_s"]=s["compute_advantage_s"]-sum(s[k] for k in
                    ("gpu_to_cpu_s","archive_s","estimator_s","writeback_s"))
                s["other_s"]=s["total_s"]-s["compute_advantage_s"]
                with (outdir()/"cw-adv-phases.jsonl").open("a") as f:
                    f.write(json.dumps(s,allow_nan=False)+"\n")
        finally:state.reset(marker)
    rt.extract_judge_reward_tensor=fill
    rt.compute_advantage=adv
    rt.marked_timer=timed
    rt._cw_timed=True

def worker_transfers():
    """Record existing worker output .to("cpu") calls separately, outside adv. No new transfers."""
    if os.getenv("GO2_MODE") not in ("CW-GRPO","EG-GRPO","GiGPO") or not os.getenv("GO2_FAST_PROFILE","").startswith("master-v1/bench/"):return
    import sys,time
    from collections import Counter
    from pathlib import Path
    from verl import DataProto
    original=DataProto.to
    if getattr(original,"cw_observed",False):return
    calls=Counter()
    @wraps(original)
    def timed(proto,device):
        if str(device)!="cpu" or proto.batch is None:return original(proto,device)
        caller=sys._getframe(1)
        phase=caller.f_code.co_name
        if (phase not in ("generate_sequences","compute_log_prob","compute_ref_log_prob")
                or caller.f_locals.get("output") is not proto or not caller.f_code.co_filename.endswith("fsdp_workers.py")):
            return original(proto,device)
        del caller
        nbytes=sum(t.numel()*t.element_size() for t in proto.batch.values() if torch.is_tensor(t) and t.is_cuda)
        rank=torch.distributed.get_rank() if torch.distributed.is_initialized() else 0
        calls[phase]+=1
        t=clock()
        result=original(proto,device)
        elapsed=clock()-t
        row=dict(phase=phase,rank=rank,call=calls[phase],epoch=time.time(),cuda_bytes=nbytes,to_cpu_wall_s=elapsed)
        path=Path(os.environ["GO2_CASE"])/f"cw-worker-transfers-{rank}-{os.getpid()}.jsonl"
        with path.open("a") as f:f.write(json.dumps(row)+"\n")
        return result
    timed.cw_observed=True
    DataProto.to=timed
