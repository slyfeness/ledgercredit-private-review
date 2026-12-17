from pathlib import Path
import json, os, re
p=Path(os.environ["OUT"])
log=max(p.glob("bench-*.log"),key=lambda x:x.stat().st_mtime)
events=[l.split() for l in log.read_text().splitlines() if re.match(r"^20\d\d-\d\d-\d\dT",l)]
assert events[-1][1]=='BENCH_EXIT'
def last(label):return [v for v in events if v[1]==label][-1]
assert last("CASE_END")[-1]=="completed"
mid=last("BENCH_EXIT")[2]
m=json.loads(Path("logs/gpu-idle-bench-"+mid+".json").read_text())
assert len(m)==4
result=dict(allocation="227951",judge_ready=last("JUDGE_READY")[0],judge_ended=last("JUDGE_ENDED")[0],judge_step=last("JUDGE_ENDED")[2],retrieval_step=last("RETRIEVE_ENDED")[2],end_memory_mib=m,events=events)
(p/"SERVICE.json").write_text(json.dumps(result,indent=2)+"\n")
print(result)
