import collections
from datetime import datetime, timezone
import json
import math
import os
import re
import shutil
import statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def read(path):
    return json.loads(Path(path).read_bytes())

def records(path):
    p=Path(path)
    return [json.loads(x) for x in p.read_bytes().splitlines()] if p.exists() else []

def store(path, data):
    path=Path(path)
    temp=path.with_suffix(".pending")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    temp.replace(path)

def initial(run):
    val=records(run/"validation.jsonl")[-1]
    earlier=Path(os.environ["PRE"])
    previous=next(r for r in records(earlier/"run"/"validation.jsonl") if r["step"]==0)
    frac=float(os.environ["GRPO_KV_FRACTION"])
    gpu=[line.split(",") for line in (run/"gpu.csv").read_text().splitlines()]
    peak={}
    for _,card,mem in (row for row in gpu if len(row)==3):
        if mem.strip().isdigit():
            peak[card.strip()]=max(peak.get(card.strip(),0),int(mem))
    log=(run/"train.raw").read_text()
    prefill=re.findall(r"#new-token: (\d+), #cached-token: (\d+), full token usage: ([0-9.]+), mamba usage: ([0-9.]+), #running-req: (\d+), #queue-req: (\d+)",log)
    tokens=sum(int(x[0])+int(x[1]) for x in prefill)
    cached=sum(int(x[1]) for x in prefill)
    judge_s=sum(r["judge_s"] for r in records(run/"judge.jsonl") if r["tag"]=="val0")
    comp={}
    for name,directory in (("prior",earlier/"run"),("now",run)):
        rows=[x["stats"] for x in records(directory/"reward_audit.jsonl") if x["stats"]["validation"] and x["stats"]["step"]==0]
        assert len(rows) == (400 if name=="prior" else 200)
        per_q=collections.defaultdict(list)
        for x in rows:
            per_q[x["qid"]].append(x["executed_seconds"]/max(1,x["gen"]))
        comp[name]=dict(n=len(rows),seconds_per_generated_token={q:statistics.mean(v) for q,v in per_q.items()})
    matched=set(comp["prior"]["seconds_per_generated_token"])&set(comp["now"]["seconds_per_generated_token"])
    assert len(matched)==100
    by_q=statistics.median(comp["now"]["seconds_per_generated_token"][q]/comp["prior"]["seconds_per_generated_token"][q] for q in matched)
    wall_per_trajectory=(val["seconds"]/200)/(previous["seconds"]/400)
    # Validation uses different replica counts. Require both realized wall time per
    # trajectory and matched-question latency per generated token to support a slowdown.
    fallback=frac==0.60 and wall_per_trajectory>1 and by_q>1
    status=dict(index_memory=frac,validation_seconds=val["seconds"],baseline_validation_seconds=previous["seconds"],
                validation_trajectories=200,baseline_trajectories=400,validation_judge_seconds=judge_s,
                cache_hit_tokens=cached,cache_total_tokens=tokens,cache_hit_rate=cached/tokens if tokens else None,
                max_kv=max((float(x[2]) for x in prefill),default=None),
                max_mamba=max((float(x[3]) for x in prefill),default=None),
                max_queue=max((int(x[5]) for x in prefill),default=None),peak_mib=peak,
                val_seconds_per_trajectory_ratio=wall_per_trajectory,
                median_question_latency_per_generated_token_ratio=by_q,fallback_to_point30=fallback,
                baseline_status="PRE step 0, completed at 0.30")
    store(run/"INIT.json",status)
    if fallback:
        (run/"FALLBACK_BEFORE_UPDATE").touch()
        raise RuntimeError("0.60 validation was slower on both recorded comparisons")
    started={"attempt":str(run),"step":0,
             "restart_launch_utc":(run/"START_UTC").read_text().strip(),
             "first_update_ready_utc":datetime.now(timezone.utc).isoformat(),
             **status}
    store(run/"STARTED.json",started)
    store(ROOT/"STARTED.json",started)
    print("FORMAL_TRAINING_START",json.dumps(status),flush=True)

def milestone(run,step):
    latest=next(v for v in reversed(records(run/"metrics.jsonl")) if v["step"]==step)
    marked=next(v for v in reversed(records(run/"monitor.jsonl")) if v["step"]==step)
    group=next(v for v in reversed(records(run/"groups.jsonl")) if v["step"]==step and not v["validation"])
    times=[v["timings"]["step"] for v in records(run/"metrics.jsonl") if v["step"]<=step and "testing" not in v["timings"]]
    info=dict(matching_ids=latest["matched_ids"],total_ids=latest["total_ids"],
              group_mix=sum(0<x["correct"]<8 for x in group["groups"]),**marked)
    if not math.isfinite(info["step_s"]):
        raise FloatingPointError("nonfinite step timing")
    if step >= 3:
        steady=[v for v in records(run/"metrics.jsonl") if v["step"] in (2,3)]
        if len(steady)==2:
            init=read(run/"INIT.json")
            phase_names=("gen","reward","old_log_prob","ref","update_actor","retrieval_index_load","retrieval_index_release","step")
            phase_avg={key:statistics.mean(v["timings"].get(key,0) for v in steady) for key in phase_names}
            validation_s=init.get("planned_validation_runs",6)*init["validation_seconds"]
            info.update(phase_average_steps_2_3=phase_avg,estimated_100_steps_s=100*phase_avg["step"],
                        estimated_validation_s=validation_s,estimated_full_run_s=100*phase_avg["step"]+validation_s)
    if step==3 and (run/"STARTED.json").exists():
        started=read(run/"STARTED.json")
        steps=records(run/"metrics.jsonl")
        started["first_three_step_timings"]=[dict(step=x["step"], timings=x["timings"]) for x in steps if x["step"] in (1,2,3)]
        for key in ("phase_average_steps_2_3","estimated_100_steps_s","estimated_validation_s","estimated_full_run_s"):
            if key in info:
                started[key]=info[key]
        store(run/"STARTED.json",started)
        store(ROOT/"STARTED.json",started)
    store(run/f"MILESTONE-{step:03d}.json",info)
    store(ROOT/"PROGRESS.json",{"attempt":str(run),"mean_nonval_step_s":statistics.mean(times) if times else None,**info})
    print("TRAINING_MILESTONE",step,json.dumps(info,ensure_ascii=False),flush=True)

def checkpoint(run,step):
    current=run/f"global_step_{step}"
    required=[current/"data.pt"]+[current/"actor"/f"{key}_world_size_4_rank_{rank}.pt"
          for key in ("model","optim","extra_state") for rank in range(4)]
    assert all(p.is_file() and p.stat().st_size>0 for p in required)
    assert (run/"latest_checkpointed_iteration.txt").read_text().strip()==str(step)
    store(current/"RESUME_READY.json",{"step":step,"bytes":{str(p.relative_to(current)):p.stat().st_size for p in required}})
    if step<=10:
        return
    previous=run/f"global_step_{step-10}"
    if not previous.is_dir():
        # Never prune a checkpoint inherited from a different run.
        inherited=Path(os.environ["RESUME_CHECKPOINT"]).resolve(strict=True)
        assert inherited.name==previous.name and inherited.parent!=run.resolve()
        return
    assert not previous.is_symlink() and previous.resolve().parent==run.resolve() and run.resolve().is_relative_to(ROOT)
    assert not (previous/"actor").is_symlink()
    assert all((previous/"actor"/f"model_world_size_4_rank_{i}.pt").is_file() for i in range(4))
    obsolete=[previous/"data.pt"]+[previous/"actor"/f"{key}_world_size_4_rank_{rank}.pt"
              for key in ("optim","extra_state") for rank in range(4)]
    for path in obsolete:
        assert not path.is_symlink() and path.resolve().is_relative_to(ROOT)
        path.unlink(missing_ok=True)
    old=previous/"RESUME_READY.json"
    if old.is_file():
        old.rename(previous/"WEIGHTS_ONLY.json")
