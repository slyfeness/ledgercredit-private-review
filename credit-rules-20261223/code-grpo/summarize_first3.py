from pathlib import Path
import collections
from datetime import datetime, timezone
import json
import math

r=Path("run-060-restart")
def records(name):
    return [json.loads(x) for x in (r/name).read_bytes().splitlines() if x]
policy = {v["step"]:v for v in records("metrics.jsonl")}
opt = {v["step"]:v for v in records("optimization.jsonl")}
groups = {v["step"]:v["groups"] for v in records("groups.jsonl") if not v["validation"]}
audits = {v["step"]:v for v in records("check.jsonl")}
judge = {v["tag"]:v for v in records("judge.jsonl") if v["tag"].startswith("train")}
rewards = collections.defaultdict(list)
for v in records("reward_audit.jsonl"):
    if not v["stats"]["validation"]:
        rewards[v["stats"]["step"]].append(v)
gpu=[]
for rows in (r/"gpu.csv").read_text().splitlines():
    fields=rows.strip().split(",")
    if len(fields)!=3 or not fields[-1].strip().isdigit():
        continue
    timestamp,index,mem=fields
    stamp=datetime.strptime(timestamp.strip(),"%Y/%m/%d %H:%M:%S.%f").replace(tzinfo=timezone.utc).timestamp()
    gpu.append((stamp,int(index),int(mem)))
v0,=records("validation.jsonl")
stats=[]
for step in sorted(policy.keys() & opt.keys() & audits.keys() & groups.keys())[:3]:
    m=policy[step]
    o=opt[step]
    check=audits[step]
    j=judge[f"train{step}"]
    times=m["timings"]
    end=m["epoch"]
    begin=end-times["step"]
    peaks={i:max(mem for t,k,mem in gpu if i==k and begin<=t<=end) for i in sorted({x[1] for x in gpu})}
    rs=rewards[step]
    assert len(rs)==len({x["stats"]["request"] for x in rs})==128
    assert m["logprob"]["max"]>=0 and math.isfinite(m["grad_norm"])
    bad=sum(x["judge"]["label"]!=x["stats"]["hit"] or x["assigned"]!=x["stats"]["reward"] or x["assigned"]!=x["judge"]["label"]*(0.25 if x["stats"]["penalty"] else 1.0) for x in rs)
    ps=dict(step=step,seconds=times["step"], sampled=times["gen"], reward_stage=times["reward"],
            old=times["old_log_prob"], ref=times["ref"], updated=times["update_actor"],
            retrieval_move=times["retrieval_index_load"]+times["retrieval_index_release"],
            peak_mib=peaks, average_reward=sum(x["assigned"] for x in rs)/128,
            positives=sum(x["assigned"]>0 for x in rs), bad_rewards=bad,
            id_match=m["matched_ids"], total_ids=m["total_ids"], position_errors=check["misaligned_tokens"],
            advantage_error=check["advantages_max_abs"], logprob=m["logprob"],
            judge_calls=j["sent"], judge_errors=j["failed"],
            mixed=sum(0<x["correct"]<8 for x in groups[step]), grad=m["grad_norm"],
            kl=o["metrics"].get("actor/kl_loss"), ppo_kl=o["metrics"].get("actor/ppo_kl"), lr=o["metrics"].get("actor/lr"),
            tool_checked=sum(x["stats"]["received"] for x in rs),
            tool_unmatched=sum(x["stats"]["missing_tool_text"] for x in rs))
    stats.append(ps)
summary=dict(steps=stats,val_s=v0["seconds"])
if len(stats)==3:
    secs=(stats[1]["seconds"]+stats[2]["seconds"])/2
    summary.update(avg_secs=secs,train_hours=100*secs/3600,including_val_hours=(100*secs+6*v0["seconds"])/3600,
                   remaining_hours=(97*secs+5*v0["seconds"])/3600)
print(json.dumps(summary,ensure_ascii=False,indent=2))
