"""Read only the benchmark overlay, launcher, software and allocator counters."""
from pathlib import Path
import hashlib,json,os
y=Path(os.environ['OUT'])
p=y/'DUAL_9B'
overlay=y/'private/duals1'
case=Path(os.environ['DATA'])/'cycle-duals9/CW-GRPO-9B/attempt-1'
torch=Path(os.environ['w'])/'cwtorch/torch/cuda/memory.py'
src={'worker':overlay/'verl/workers/fsdp_workers.py','device':overlay/'verl/utils/device.py',
     'memory':torch,'launcher':overlay/'run_case_detail.sh','activate':Path(os.environ['w'])/'deliver/ENV/activate.sh',
     'configure':Path(os.environ['j'])/'code/configure.py','ray':case/'LAUNCH.json','resolved':case/'RESOLVED_CONFIG.yaml'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
env=('PYTORCH_CUDA_ALLOC_CONF','PYTORCH_ALLOC_CONF')
audit={'sources':{k:sha(v) for k,v in src.items()},'cpu_step_env_set':{k:k in os.environ for k in env},
    'explicit_config':{k:[name for name in env if name in path.read_text()] for k,path in src.items() if k not in ('worker','memory','device')}}
audit['source_lines']={}
for key,indices in [('worker',[712,760,946,955]),('device',[28,93,94]),('memory',[272,273,1078,1079])]:
    lines=src[key].read_text().splitlines()
    audit['source_lines'][key]={i:lines[i-1].strip() for i in indices}
stats=json.loads((p/'STATS.json').read_text())
audit['samples']=[]
for f in sorted(case.glob('gpumem-*.jsonl')):
    assert sha(f)==stats['files'][f.name]
    for idx,line in enumerate(f.read_text().splitlines()):
        rec=json.loads(line)
        vals={k:rec[k] for k in ('rank','phase','num_alloc_retries','num_ooms','inactive_split_bytes.all.current')}
        audit['samples'].append(dict(step=idx//2+1,**vals))
assert len(audit['samples'])==16
(p/'ALLOCATOR.json').write_text(json.dumps(audit,indent=2)+'\n')
