"""Run the additive FAST_FINAL arms inside the existing allocation."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import time

import resume as runtime

root = Path.cwd()
names = [("CW-GRPO-base-4B","cw","4B"),("GiGPO-4B","gi","4B"),
         ("CW-GRPO-base-9B","cw","9B"),("GiGPO-9B","gi","9B")]
log = root/"proof/FAST_FINAL_DECISIONS.json"
decisions = []
device = None
initial = None

def read(path):
    return json.loads(path.read_text())

def record(**facts):
    decisions.append(facts)
    tmp = log.with_suffix(".part")
    tmp.write_text(json.dumps(decisions,ensure_ascii=False,indent=2)+"\n")
    tmp.replace(log)

def latest(profile, name):
    cases = sorted((root/"cases/fast"/profile/name).glob("attempt-*/STATUS.json"))
    return cases[-1].parent if cases else None

def second(case):
    if case is None or read(case/"STATUS.json")["status"] != "completed":
        return None
    return next((row for row in map(json.loads,(case/"metrics.jsonl").read_text().splitlines())
                 if row["step"] == 2), None)

def step_wall(case):
    result = second(case)
    if result is None:
        return None
    prompt = [r["seconds"] for p in case.glob("prompt-logits-rank-*.jsonl")
              for r in map(json.loads,p.read_text().splitlines()) if r["step"] == 2]
    return result["timings"]["step"]-max(prompt,default=0)

def params(case):
    launch = read(case/"LAUNCH.json")["overrides"]
    return dict(offload="baseline", memory=float(launch["actor_rollout_ref.rollout.gpu_memory_utilization"]),
                mtp=False, dynamic=False, retrieval=(case/"RETRIEVAL_DEVICE.txt").read_text().strip(),
                tiles=next((json.loads(val) for key,val in launch.items()
                            if key.endswith(".GO2_LOGIT_CHUNK_ROWS")), "0"))

def prepare_retrieval(wanted):
    global device
    if device == wanted:
        return
    if device is not None:
        runtime.stop_service("retrieve")
        runtime.require_idle(initial,"fast-final-retrieval-switch")
    runtime.start_service("retrieve",wanted)
    runtime.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
    runtime.warm_retrieval()
    device = wanted

def measure(model, stage, config, mode="speed", cards="four", export="", case_name=None, export_only=False):
    name, engine, size = model
    case_name = case_name or name
    profile = "fast-final/"+stage
    previous = latest(profile,case_name)
    if previous is not None and not (previous/"EXPORT_RETRY.json").is_file():
        status = read(previous/"STATUS.json")["status"]
        if status in ("algorithm_or_numeric","unclassified"):
            raise RuntimeError(f"Previous FAST_FINAL attempt stopped for {case_name}: {status}")
        return previous,status
    prepare_retrieval(config["retrieval"])
    os.environ.update(GO2_FAST_PROFILE=profile, GO2_FAST_FINAL="1", GO2_REMOVE_PADDING="1",
        GO2_RMPAD_NOW="1", GO2_FAST_OFFLOAD=config["offload"], GO2_NO_OFFLOAD="0",
        GO2_FAST_MEM=str(config["memory"]), GO2_FAST_MTP=str(int(config["mtp"])),
        GO2_DYNAMIC_BATCH=str(int(config["dynamic"])), GO2_FAST_TP="", GO2_FAST_GRAPH="0",
        GO2_FAST_EXPORT=export, GO2_FAST_EXPORT_ONLY=str(int(export_only)), GO2_RETRIEVAL_DEVICE=config["retrieval"],
        GO2_LOGIT_CHUNK_OVERRIDE=str(config["tiles"]))
    runtime.measure(case_name,engine,mode,size,cards,runtime.gpu_memory())
    case = latest(profile,case_name)
    if case is None:
        raise RuntimeError(f"No Slurm attempt receipt for {stage}: {case_name}")
    status = read(case/"STATUS.json")["status"]
    return case, status

def select(model, stage, base, config, trial, *, export=""):
    case,status = measure(model,stage,trial,export=export)
    baseline_time = step_wall(base)
    wall = step_wall(case)
    keep = wall is not None and (baseline_time is None or wall < baseline_time)
    record(model=model[0], stage=stage, config=trial, path=str(case.relative_to(root)), status=status,
           prior=str(base.relative_to(root)), old_step_2=baseline_time, new_step_2=wall,
           speedup=baseline_time/wall if wall and baseline_time else None, retained=keep)
    runtime.stamp(f"FAST_FINAL_ARM {model[0]} {stage} {status} keep={keep}")
    return (case,trial) if keep else (base,config), status

def main():
    global initial
    formal = root/"logs/RMPAD_FORMAL_EXIT.json"
    assert formal.exists() and read(formal)["reason"] in ("complete","complete_with_environment_failures")
    bases = {m[0]:latest("rmpad-now",m[0]) for m in names}
    available = [model for model in names if second(bases[model[0]]) is not None]
    measured = [model for model in names if bases[model[0]] is not None]
    for name, _, _ in names:
        if name not in {model[0] for model in available}:
            record(model=name,stage="baseline_unavailable",status="environment_failure",
                   path=str(bases[name].relative_to(root)) if bases[name] else None)
    assert not (root/"logs/FAST_FINAL_EXIT.json").exists()
    winner = {model[0]:(bases[model[0]],params(bases[model[0]])) for model in available}
    reason = "complete"
    with runtime.LOCK.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert runtime.state().startswith("227951 RUNNING ")
        initial = runtime.gpu_memory()
        assert all(v<=16 for v in initial.values())
        runtime.stamp("FAST_FINAL_BEGIN")
        try:
            # Reload affected arms under the corrected parser if their successful
            # two-step timing started before the source verification was added.
            for model in available:
                name=model[0]
                base,cfg=winner[name]
                if not (base/"THINK_BOUNDARY_SOURCE.sha256").is_file():
                    fixed,status=measure(model,"00-thinking-boundary",cfg)
                    record(model=name,stage="00-thinking-boundary",status=status,
                           prior=str(base.relative_to(root)),path=str(fixed.relative_to(root)),
                           old_step_2=step_wall(base),new_step_2=step_wall(fixed),retained=status=="completed")
                    if status!="completed":
                        raise RuntimeError(f"Corrected parser benchmark did not finish for {name}: {status}")
                    winner[name]=(fixed,cfg)
            runtime.stamp("FAST_FINAL_PHASE_DONE corrected-parser-baselines")
            for model in measured:
                name,engine,size = model
                base,cfg = winner.get(name, (bases[name],params(bases[name])))
                dump = "GRPO" if name == "CW-GRPO-base-4B" else ""
                candidate,status = select(model,"01-no-offload",base,cfg,dict(cfg,offload="none"),export=dump)
                if status=="memory_environment" and size=="9B":
                    candidate,_ = select(model,"01-optimizer-offload",base,cfg,dict(cfg,offload="optimizer"))
                if step_wall(candidate[0]) is not None:
                    winner[name] = candidate
            runtime.stamp("FAST_FINAL_PHASE_DONE offload")
            for model in (m for m in measured if m[0] in winner):
                name,engine,size = model
                base,cfg = winner[name]
                # Up to three alternative memory settings after the initial 0.50 arm.
                # Select by step wall time, with all adjustments measured against the same prior arm.
                trials = [0.50,0.65,0.75,0.85]
                previous_limit = cfg["memory"]
                best = (base,cfg)
                largest_working = previous_limit
                for limit in trials:
                    if limit == previous_limit:
                        continue
                    candidate,status = select(model,f"02-memory-{round(limit*100):02d}",base,cfg,dict(cfg,memory=limit))
                    if status=="completed":
                        largest_working = max(largest_working,limit)
                        if step_wall(candidate[0]) < step_wall(best[0]):
                            best = candidate
                    elif status=="memory_environment" and limit > largest_working:
                        break
                    elif status!="memory_environment":
                        break
                winner[name]=best
                chosen = str(best[0].relative_to(root))
                for trial_record in decisions:
                    if trial_record["model"] == name and trial_record["stage"].startswith("02-memory-"):
                        trial_record["retained"] = trial_record.get("path") == chosen
                record(model=name,stage="02-memory-chosen",largest_working=largest_working,
                       selected_memory=best[1]["memory"],path=chosen)
            # Test the requested first memory setting even if the original arm
            # could not time step two. In that case there is no speedup denominator.
            for model in measured:
                name,engine,size = model
                if name in winner:
                    continue
                base = bases[name]
                cfg = params(base)
                if cfg["memory"] == .50:
                    continue
                candidate,status = select(model,"02-memory-50-recovery",base,cfg,dict(cfg,memory=.50))
                if status=="completed":
                    winner[name]=candidate
            runtime.stamp("FAST_FINAL_PHASE_DONE memory")
            for model in (m for m in names if m[0] in winner):
                name=model[0]
                base,cfg=winner[name]
                candidate,status=select(model,"03-mtp",base,cfg,dict(cfg,mtp=True))
                winner[name]=candidate
            runtime.stamp("FAST_FINAL_PHASE_DONE mtp")
            for name,(case,cfg) in winner.items():
                record(model=name,stage="winner",path=str(case.relative_to(root)),config=cfg,step_2_seconds=step_wall(case))
            model = names[0]
            case,cfg = winner.get(model[0], (bases[model[0]], params(bases[model[0]])))
            initial_grpo = latest("fast-final/01-no-offload",model[0])
            if initial_grpo is None or not (initial_grpo/"DUMP_DONE.json").is_file():
                dump,status = measure(model,"05-grpo-wire",cfg,mode="GRPO",export="GRPO",export_only=True)
                record(model="GRPO",stage="check-B",path=str(dump.relative_to(root)),status=status)
            else:
                record(model="GRPO",stage="check-B",path=str(initial_grpo.relative_to(root)),
                       status=read(initial_grpo/"STATUS.json")["status"])
            if model[0] not in winner:
                record(model=model[0],stage="wiring_uses_last_measurable_settings",config=cfg,path=str(case.relative_to(root)))
            # CW-GRPO is benchmarked on two policy cards next to its temporary Judge.
            prepare_retrieval("cpu")
            runtime.start_service("judge",runtime.PORT)
            runtime.health(f"http://127.0.0.1:{runtime.PORT}/v1/models","judge",480)
            try:
                cw,status=measure(model,"05-cw-judge",dict(cfg,retrieval="cpu"),mode="CW-GRPO",
                                  cards="two",export="CW-GRPO",case_name="CW-GRPO-4B")
                record(model="CW-GRPO-4B",stage="check-B",path=str(cw.relative_to(root)),status=status)
            finally:
                runtime.stop_service("judge")
            runtime.stamp("FAST_FINAL_PHASE_DONE CW-GRPO")
            eg,status=measure(model,"05-eg-placeholder",cfg,mode="EG-GRPO",export="EG-GRPO",
                              case_name="EG-GRPO-4B-PLACEHOLDER")
            record(model="EG-GRPO-4B-PLACEHOLDER",stage="check-B",path=str(eg.relative_to(root)),status=status)
            runtime.stamp("FAST_FINAL_PHASE_DONE EG-GRPO")
        except Exception as exc:
            reason=str(exc)
            runtime.stamp("FAST_FINAL_STOP "+reason)
            raise
        finally:
            try:
                for proc,marker in list(runtime.RUNNING.values()):
                    runtime.kill(proc,marker)
                runtime.stop_service("judge")
                runtime.stop_service("retrieve")
                runtime.require_idle(initial,"fast-final-final")
            except Exception as error:
                reason = f"{reason}; teardown error: {error}"
                runtime.stamp("FAST_FINAL_TEARDOWN_ERROR "+str(error))
                raise
            finally:
                receipt = root/"logs/FAST_FINAL_EXIT.json"
                receipt.write_text(json.dumps({"reason":reason,"job":runtime.state()})+"\n")

if __name__=="__main__":
    main()
