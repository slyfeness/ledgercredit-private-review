"""Read-only aggregation of the stopped EG experiment. No model or Judge calls."""
from pathlib import Path
from collections import Counter
import json,hashlib,os
root=Path.cwd()
d=root/'cases/fast/master-v1/bench/01-projection/EG-GRPO-4B/attempt-1'
out=root/'staging/master_plan_v1'
def read(name):
 return json.loads((d/name).read_text())
a=read('delta-1.json')
assert not a['accepted']
b=read("rollout-receipts.jsonl")
status=read('STATUS.json')
judge=read('eg-outcome-1.json')
peaks={}
for x in (d/'gpu.csv').read_text().splitlines():
 t,i,n=x.split(',')
 peaks[i.strip()]=max(peaks.get(i.strip(),0),int(n))
tops=[]
for t in a.pop('top20'):
 tops.append({k:t[k] for k in ('batch_index','round','pos','distance','sglang','training','delta','token_id')})
summary=dict(rows=len(set(x["batch_index"] for x in tops)),positive=sum(x['sglang']>x['training'] for x in tops),
    before_tool=sum(x['distance'] is None for x in tops),round_counts=dict(Counter(x['round'] for x in tops)),max20_share_of_total_abs=sum(x['delta'] for x in tops)/(a['generated']*a['mean']))
j={k:v for k,v in judge.items() if k not in ['excluded','rows']}
j.update(exclusions=len(judge["excluded"]),outcomes=dict(Counter(str(r['outcome']) for r in judge['rows'])))
z=root.parent/'cwsite/sglang/srt'
files=[z/p for p in ['layers/sampler.py','sampling/sampling_batch_info.py','sampling/penaltylib/presence_penalty.py','model_executor/model_runner.py']]
files +=[root/'code/head_adapter.py',root/'code/gate.py',root/'work/CW-GRPO/verl/workers/actor/dp_actor.py',root/'work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py',root/'work/CW-GRPO/verl/trainer/ppo/ray_trainer.py']
sha={str(f.relative_to(root.parent)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
report=dict(method='EG-GRPO',model='Qwen3.5-4B',evidence="PLACEHOLDER",attempt=status,rollout=b,diagnostics=a,top20=tops,concentration=summary,
   judge=j,peak_device_mib_sampled=peaks,after_cleanup_mib=json.loads((root/'logs/gpu-idle-bench-1797481918.json').read_text()),
   config_sha256=hashlib.sha256((d/'RESOLVED_CONFIG.yaml').read_bytes()).hexdigest(),code_sha256=sha,
   metrics_exists=(d/'metrics.jsonl').exists(),dump_done=(d/'DUMP_DONE.json').exists())
print(summary,j,peaks)
(out/'EG_STOP.json').write_text(json.dumps(report,indent=2)+'\n')
