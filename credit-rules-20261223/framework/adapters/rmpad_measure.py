"""Run only the approved rmpad arm after the position and numeric gates pass."""
import fcntl
import json
import os
from pathlib import Path
import resume as runtime

root=Path.cwd()
models=[("CW-GRPO-base-4B","cw","4B"),("GiGPO-4B","gi","4B"),
        ("CW-GRPO-base-9B","cw","9B"),("GiGPO-9B","gi","9B")]

def main():
    assert (root/"proof/RMPAD_PASS.md").stat().st_size > 0
    long = json.loads((root/"proof/FAST_CHECK_rmpad.json").read_text())
    assert long["accepted"]
    diagnostic = json.loads((root/"staging/rmpad-diag-20261216/evidence/RESULTS.json").read_text())
    selected = diagnostic["bf16"]["rmpad"]["vs_D"]["selected_logprob"]
    maximum = diagnostic["all_effective_logits_max"]
    assert selected["count"] == 671 and selected["mean"] <= 0.015 and selected["p95"] <= 0.07
    assert maximum["region_of_logit_position"] == "prompt"
    assert not maximum["literal_response_mask_at_logit_index"]
    assert not maximum["response_mask_at_predicted_token"]
    os.environ.update(GO2_FAST_PROFILE="rmpad-now",GO2_REMOVE_PADDING="1",GO2_DYNAMIC_BATCH="0",
                      GO2_NO_OFFLOAD="0",GO2_FAST_MTP="0",GO2_FAST_MEM="",GO2_FAST_TP="",
                      GO2_RMPAD_NOW="1")
    reason="complete"
    environment_failures=[]
    current=None
    with runtime.LOCK.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert runtime.state().startswith("227951 RUNNING ")
        initial=runtime.gpu_memory()
        assert all(x<=16 for x in initial.values())
        try:
            for name,engine,model in models:
                passed=False
                # Retain the GPU Flat index unless a memory failure requires CPU Flat.
                cases=root/"cases/fast/rmpad-now"/name
                attempted=sorted(cases.glob("attempt-*/STATUS.json"))
                if attempted and json.loads(attempted[-1].read_text())["status"]=="completed":
                    continue
                for attempt in range(len(attempted),4):
                    # Attempt 2 uses the approved CPU Flat fallback. If a later
                    # retry is needed, recover the fast exact GPU search and
                    # use the smaller authorized train-time log-softmax tiles.
                    retry_telemetry = (
                        attempt == len(attempted) and bool(attempted)
                        and (attempted[-1].parent/"TELEMETRY_RETRY.json").is_file()
                    )
                    device="cpu" if attempt==1 and not retry_telemetry else "gpu"
                    os.environ["GO2_RETRIEVAL_DEVICE"]=device
                    if current!=device:
                        if current:
                            runtime.stop_service("retrieve")
                            runtime.require_idle(initial,"rmpad-retrieval-switch")
                        runtime.start_service("retrieve",device)
                        runtime.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
                        runtime.warm_retrieval()
                        current=device
                    os.environ.pop("GO2_LOGIT_CHUNK_OVERRIDE",None)
                    if attempt>=2:
                        os.environ["GO2_LOGIT_CHUNK_OVERRIDE"]="512" if attempt==2 else "256"
                    hardware=runtime.gpu_memory()
                    if runtime.measure(name,engine,"speed",model,"four",hardware):
                        passed=True
                        break
                    prior=sorted((root/"cases/fast/rmpad-now"/name).glob("attempt-*/STATUS.json"))
                    if not prior:break
                    state=json.loads(prior[-1].read_text())["status"]
                    if state!="memory_environment" and not (prior[-1].parent/"CANCEL_REASON.json").exists():
                        if state=="environment":
                            break
                        raise RuntimeError(f"{name}: {state}; no permitted fix established")
                if not passed:
                    environment_failures.append(name)
                    runtime.stamp("RMPAD_NOW_GROUP_ENVIRONMENT_FAILED "+name)
                    continue
                runtime.stamp("RMPAD_NOW_GROUP_DONE "+name)
            if environment_failures:
                reason="complete_with_environment_failures"
        except Exception as error:
            reason=str(error)
            raise
        finally:
            for proc,marker in list(runtime.RUNNING.values()):
                runtime.kill(proc,marker)
            runtime.stop_service("retrieve")
            runtime.require_idle(initial,"rmpad-now-final")
            (root/"logs/RMPAD_FORMAL_EXIT.json").write_text(json.dumps({"reason":reason,"environment_failures":environment_failures,"job":runtime.state()})+"\n")

if __name__=="__main__":
    main()
