import torch,os,time,json
from pathlib import Path
def snapshot(phase):
    rank=torch.distributed.get_rank()
    dev=torch.cuda.current_device()
    stat=torch.cuda.memory_stats()
    f,t=torch.cuda.mem_get_info()
    row=dict(rank=rank,phase=phase,ts=time.time(),free=f,total=t,uuid=str(getattr(torch.cuda.get_device_properties(dev),'uuid','')))
    for key in ('allocated_bytes.all.current','allocated_bytes.all.peak','reserved_bytes.all.current','reserved_bytes.all.peak','inactive_split_bytes.all.current','num_alloc_retries','num_ooms'):
        row[key]=stat[key]
    with (Path(os.environ['GO2_CASE'])/f'gpumem-{rank}.jsonl').open('a') as fh:print(json.dumps(row),file=fh)
    if phase=='before':torch.cuda.reset_peak_memory_stats()
