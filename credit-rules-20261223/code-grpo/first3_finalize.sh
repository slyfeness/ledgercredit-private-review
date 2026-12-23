source env.sh
export CUDA_VISIBLE_DEVICES=''
test -s run-060-restart/MILESTONE-003.json
"$py" summarize_first3.py >run-060-restart/FIRST3_VERIFIED.json
"$py" - <<'PY'
from pathlib import Path
import json
r=Path("run-060-restart")
read=lambda n:json.loads(Path(n).read_bytes())
initial=read(r/"STARTED-before-step3.json")
milestone=read(r/"MILESTONE-003.json")
metrics=[json.loads(x) for x in (r/"metrics.jsonl").read_bytes().splitlines()]
summary=read(r/"FIRST3_VERIFIED.json")
assert len(summary["steps"])==3
assert all(x["bad_rewards"]==0 and x["id_match"]==x["total_ids"] and x["position_errors"]==0 for x in summary["steps"])
initial["first_three_step_timings"]=[{"step":x["step"],"timings":x["timings"]} for x in metrics if x["step"] in (1,2,3)]
assert len(initial["first_three_step_timings"])==3
for key in ("phase_average_steps_2_3","estimated_100_steps_s","estimated_validation_s","estimated_full_run_s"):
    initial[key]=milestone[key]
for p in (r/"STARTED.json",Path("STARTED.json")):
    temp=p.with_suffix(".pending")
    temp.write_text(json.dumps(initial,ensure_ascii=False,indent=2)+"\n")
    temp.replace(p)
print(json.dumps(summary,ensure_ascii=False,indent=2))
PY
