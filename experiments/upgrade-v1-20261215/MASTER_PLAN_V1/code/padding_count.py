from pathlib import Path
import math,re,json
log=Path("cases/fast/rmpad-now/GiGPO-4B/attempt-2")
lengths=re.findall(r'episode/length/mean:([\d.]+)',(log/"train.raw").read_text(errors="replace"))
steps=[json.loads(r) for r in (log/"metrics.jsonl").read_text().splitlines()]
assert len(steps)==len(lengths)==2
out=[]
for length,step in zip(lengths,steps):
 assert step["trajectories"]==128
 cand=[n for n in range(128,513) if abs(n/128-float(length))<0.000501]
 assert len(cand)==1
 raw=cand[0]
 assert math.ceil(raw/4)*4==step["call_count"]
 for scale,divisor,gpu in [(1,4,4),(1,128,4),(10,128,8),(10,256,8)]:
  size=raw*scale
  effective=math.ceil(size/divisor)*divisor
  local=effective//gpu
  vmini=512//gpu
  micro=16
  groups=[math.ceil(min(vmini,local-i)/micro) for i in range(0,local,vmini)]
  out.append(dict(step=step["step"],source=str(log),metric=length,extrapolated=scale>1,trajs=128*scale,rows=size,
        multiple=divisor,filled=effective,added=effective-size,extra_percent=(effective-size)*100/size,
        duplicate_share_percent=(effective-size)*100/effective,dp=gpu,per_rank=local,logical_groups=groups,
        fixed_divisor=vmini//micro,fixed_scale=[g/(vmini//micro) for g in groups],
        actual_scale=[1.0 for _ in groups]))
print(json.dumps(out,indent=1))
