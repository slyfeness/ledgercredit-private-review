from pathlib import Path
from collections import Counter,defaultdict
import os,datetime as dt
import math,struct,hashlib,json
p=Path(os.environ['OUT'])
f=Path(os.environ['B'])/'CW-GRPO-9B/attempt-1'
d=Path(os.environ['DATA'])
exec((p/'stats9.py').read_text().split('allstats={}')[0])
p=root
err=(f/'train.raw').read_text(errors='replace')
assert 'torch._foreach_sqrt(device_exp_avg_sqs)' in err and '402.00 MiB' in err and '70.94 MiB' in err
w=Counter()
for v in (Path(os.environ['b'])/'models/Qwen3.5-9B').glob('model*.safetensors'):
 with v.open('rb') as stream:
    n=struct.unpack('<Q',stream.read(8))[0]
    h=json.loads(stream.read(n))
    for k,t in h.items():
        if k=='__metadata__':continue
        w['.'.join(k.split('.')[:2]) if k.startswith('model.') else k.split('.')[0]]+=math.prod(t['shape'])
n=w["model.language_model"]+w["lm_head"]
table={str(i):{str(c):n*4*c/i/2**30 for c in [1,4,5]} for i in [2,4]}
r=read(f/'delta-1.json')
q=read(p/'CW-GRPO-1-B.json')
z=dict(method='CW-GRPO',size='9B',train_cards=2,judge_cards=2,attempt=read(f/'STATUS.json'),partial=True,
 completed_steps=0,where='step 1, first AdamW.step, torch/optim/adam.py:777 _multi_tensor_adam, torch._foreach_sqrt(device_exp_avg_sqs)',
 error=dict(allocate_mib=402,free_mib=70.94,worker_gib=77.84,retrieval_mib=422,sglang_mib=804,torch_allocated_gib=76.28,torch_unallocated_mib=110.98),
 parameter_counts=w,text_parameters=n,gib_per_card=table,release=lines(f/'retrieval-residency.jsonl')[-1],
 sampled_process_peak_mib=processes(f),completed_micro_rows_by_rank=[len(lines(x)) for x in sorted(f.glob('real-update-mini-0-*.jsonl'))],
 rollout=lines(f/'rollout-receipts.jsonl')[0],timings=lines(f/'phase-receipts.jsonl')[-1]['timings'],judge=cw(f,1),
 check_a={k:r[k] for k in ('mean','p95','max','accepted')},check_b={k:v for k,v in q.items() if k not in ['flags','sha256','per_row']},
 transfers=[x for a in sorted(f.glob('cw-worker-transfers-*.jsonl')) for x in lines(a)],
 after=read(Path('logs/gpu-idle-bench-1797517471.json')),
 digests={k:sha(f/k) for k in ['train.raw','gpu.csv','gpu-process.csv','delta-1.json','cw-adv-phases.jsonl','judge-events.jsonl','RESOLVED_CONFIG.yaml']})
save(p/'TWO_CARD_OOM.json',z)
print(z['judge']['judge_span_s'],z['sampled_process_peak_mib'],z['gib_per_card'])
