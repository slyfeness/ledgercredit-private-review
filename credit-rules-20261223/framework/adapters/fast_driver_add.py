"""Run FAST_PIPE_ADD in order after completion of the default measurements."""
import fcntl
import json
import os
from pathlib import Path
import subprocess

import resume as shared

root=Path.cwd()
models=[("CW-GRPO-base-4B","cw","4B"),("CW-GRPO-base-9B","cw","9B"),
        ("GiGPO-4B","gi","4B"),("GiGPO-9B","gi","9B")]
records=[]

def save():
    (root/"proof/FAST_ARMS.json").write_text(json.dumps(records,indent=2)+"\n")

def only_gpu(operation,*args):
    before=shared.gpu_memory()
    with (root/"logs"/f"fast-{operation}.log").open("w") as log:
        rc=subprocess.run(shared.SRUN+["--gres=gpu:1","-c12","bash",str(root/"code/fast_check.sh"),
                                      operation,*map(str,args)],stdout=log,stderr=subprocess.STDOUT).returncode
    shared.require_idle(before,"fast-preflight-"+operation)
    if rc:
        raw=(root/"logs"/f"fast-{operation}.log").read_text(errors="replace")
        if shared.classify(raw) not in ("memory_environment","environment"):
            raise RuntimeError("FAST engineering equivalence failed before evidence: "+operation)
        records.append({"phase":operation,"state":"environment_failure","returncode":rc})
        save()
    return rc==0

def snapshot(name,stage):
    return next(iter(sorted((root/"cases/fast"/stage/name).glob("attempt-*/STATUS.json"),reverse=True)),None)

def speed(model,stage,resources,rmpad=False,dynamic=False,offload=True,mem=None,mtp=False,tp=None,graph=False):
    name,engine,size=model
    os.environ.update(GO2_FAST_PROFILE=stage,GO2_REMOVE_PADDING=str(int(rmpad)),
                      GO2_DYNAMIC_BATCH=str(int(dynamic)),GO2_NO_OFFLOAD=str(int(not offload)),
                      GO2_FAST_MEM=str(mem) if mem is not None else "",GO2_FAST_MTP=str(int(mtp)),
                      GO2_FAST_TP=str(tp) if tp else "",GO2_FAST_GRAPH=str(int(graph)))
    complete=shared.measure(name,engine,"speed",size,"four",resources)
    status=snapshot(name,stage)
    state=json.loads(status.read_text())["status"] if status else "not_started"
    records.append({"phase":stage,"model":name,"state":state,"rmpad":rmpad,"dynamic":dynamic,
                    "offload":offload,"sgl_memory_fraction":mem,"mtp":mtp,"tp":tp or 1,"graph_requested":graph,
                    "evidence":str(status.parent.relative_to(root)) if status else None})
    save()
    return bool(complete)

def elapsed(status):
    if not status:
        return None
    metrics=status.parent/"metrics.jsonl"
    if not metrics.exists():
        return None
    return next((row["timings"]["step"] for row in map(json.loads,metrics.read_text().splitlines()) if row["step"]==2),None)

def guarded_equivalence():
    ok=only_gpu("rmpad")
    if not ok:
        return False
    result=json.loads((root/"proof/FAST_CHECK_rmpad.json").read_text())
    if not result["accepted"]:
        raise RuntimeError("FAST rmpad exceeded the frozen D logprob threshold")
    return True

def main():
    state=json.loads((root/"logs/TERMINAL.json").read_text())
    if state["reason"]!="complete":
        raise RuntimeError("Default workflow has a non-complete terminal state")
    reason="complete"
    checker="""import os
from pathlib import Path
data=(Path(os.environ['d'])/'CODE/hashes.py').read_text()
data=data.replace("w=Path(os.environ['w'])","w=Path(os.environ['j'])").replace("d=w/'deliver'","d=w/'proof'")
exec(compile(data,'fast-protected-hashes','exec'))
"""
    with (root/"logs/fast-algorithm-verification.txt").open("w") as log:
        subprocess.run(shared.SRUN+["--gres=none","-c4","python3","-S","-c",checker],stdout=log,stderr=subprocess.STDOUT,check=True)
    with shared.LOCK.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert shared.state().startswith("227951 RUNNING ")
        initial=shared.gpu_memory()
        assert all(v<=16 for v in initial.values())
        try:
            pad=guarded_equivalence()
            # The single-row path is checked against D before the first timing arm.
            shared.start_service("retrieve","gpu")
            shared.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            shared.warm_retrieval()
            hardware=shared.gpu_memory()
            os.environ["GO2_RETRIEVAL_DEVICE"]="gpu"
            remove={}
            if pad:
                for model in models:
                    remove[model[0]]=speed(model,"01-rmpad",hardware,rmpad=True)
            # The packed kernel itself is evaluated independently. Do not launch stock
            # dynamic training when the existing token-mean loss has different weights.
            shared.stop_service("retrieve")
            shared.require_idle(initial,"before-dynamic-equivalence")
            dyn=False
            if pad and only_gpu("dynamic"):
                eval_result=json.loads((root/"proof/FAST_CHECK_dynamic.json").read_text())
                loss=json.loads((root/"proof/FAST_DYNAMIC_LOSS.json").read_text())
                dyn=eval_result["accepted"] and loss["same_objective"]
                records.append({"phase":"02-dynamic","state":"eligible" if dyn else "threshold_or_objective_failed"})
                save()
            shared.start_service("retrieve","gpu")
            shared.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            shared.warm_retrieval()
            hardware=shared.gpu_memory()
            if dyn:
                for model in models:
                    speed(model,"02-dynamic",hardware,rmpad=True,dynamic=True)
            offloads={}
            for model in models:
                offloads[model[0]]=speed(model,"03-no-offload",hardware,rmpad=remove.get(model[0],False),
                                         dynamic=dyn,offload=False)
            memory={}
            for model in models[:2]:
                memory[model[0]]=speed(model,"04-mem-050",hardware,rmpad=remove.get(model[0],False),
                                       dynamic=dyn,mem=.5)
            graph={}
            for model in models[2:]:
                graph[model[0]]=speed(model,"04-vllm-graph",hardware,rmpad=remove.get(model[0],False),
                                     dynamic=dyn,graph=True)
            # Separate MTP arm. Keep the baseline memory fraction for this comparison.
            model=models[0]
            have_mtp=speed(model,"04-mtp-4b",hardware,rmpad=remove.get(model[0],False),dynamic=dyn,mtp=True)
            shared.stop_service("retrieve")
            shared.require_idle(initial,"before-mtp-reference")
            mtp_candidate=False
            if have_mtp:
                mtpdir=snapshot(model[0],"04-mtp-4b").parent
                if only_gpu("mtp-reference",mtpdir):
                    values=json.loads((mtpdir/"MTP_REFERENCE.json").read_text())
                    baseline_status=(snapshot(model[0],"01-rmpad") if remove.get(model[0],False)
                                     else next(iter(sorted((root/"cases"/model[0]).glob("attempt-*/STATUS.json"),reverse=True)),None))
                    off_wall,on_wall=elapsed(baseline_status),elapsed(snapshot(model[0],"04-mtp-4b"))
                    mtp_candidate=bool(values["delta_gate_passed"] and values["verification_steps"] and
                                       off_wall and on_wall and on_wall<off_wall)
                    records.append({"phase":"04-mtp-target-logprob","candidate_for_sglang_4b":mtp_candidate,
                                    "no_mtp_second_step_wall":off_wall,"mtp_second_step_wall":on_wall,"state":"pass" if values["delta_gate_passed"] else "threshold_failed",
                                    "reference":str((mtpdir/"MTP_REFERENCE.json").relative_to(root))})
                    save()
            # Use the default retrieval service for the separate TP2 arm.
            shared.start_service("retrieve","gpu")
            shared.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            shared.warm_retrieval()
            hardware=shared.gpu_memory()
            tp_winners={}
            for model in (models[1],models[3]):
                key=model[0]
                mem=.5 if memory.get(key,False) else None
                if speed(model,"04-tp2",hardware,rmpad=remove.get(key,False),dynamic=dyn,mem=mem,tp=2):
                    one=snapshot(key,"04-mem-050" if mem else "01-rmpad")
                    two=snapshot(key,"04-tp2")
                    baseline_time,two_time=elapsed(one),elapsed(two)
                    tp_winners[key]=bool(baseline_time and two_time and two_time<baseline_time)
            shared.stop_service("retrieve")
            shared.require_idle(initial,"before-combined-retrieval")
            # Include successful backend-specific candidates in that backend's timing.
            # The final common configuration excludes any backend-specific candidate.
            os.environ["GO2_FAST_BATCH_RETRIEVAL"]="1"
            shared.start_service("retrieve","gpu")
            shared.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            shared.warm_retrieval()
            hardware=shared.gpu_memory()
            for model in models:
                key=model[0]
                speed(model,"05-combined",hardware,rmpad=remove.get(key,False),dynamic=dyn,offload=not offloads.get(key,False),
                      mem=.5 if memory.get(key,False) else None,tp=2 if tp_winners.get(key,False) else None,
                      graph=graph.get(key,False),mtp=key=="CW-GRPO-base-4B" and mtp_candidate)
            if mtp_candidate:
                shared.stop_service("retrieve")
                shared.require_idle(initial,"before-combined-mtp-reference")
                combined=snapshot("CW-GRPO-base-4B","05-combined")
                if combined and json.loads(combined.read_text())["status"]=="completed":
                    only_gpu("mtp-reference",combined.parent)
        except Exception as failure:
            reason=str(failure)
            raise
        finally:
            for proc,marker in list(shared.RUNNING.values()):
                shared.kill(proc,marker)
            shared.stop_service("retrieve")
            shared.require_idle(initial,"fast-add-final")
            (root/"logs/FAST_TERMINAL.json").write_text(json.dumps({"reason":reason,"job":shared.state()})+"\n")

if __name__=="__main__":
    main()
