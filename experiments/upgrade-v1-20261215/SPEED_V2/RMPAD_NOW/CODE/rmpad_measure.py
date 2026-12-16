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
    assert (root/"logs/RMPAD_PREFLIGHT_EXIT").read_text().strip()=="0"
    assert all(json.loads((root/"proof"/name).read_text())["accepted"]
               for name in ("FAST_CHECK_rmpad.json","RMPAD_SHORT_GPU.json"))
    os.environ.update(GO2_FAST_PROFILE="rmpad-now",GO2_REMOVE_PADDING="1",GO2_DYNAMIC_BATCH="0",
                      GO2_NO_OFFLOAD="0",GO2_FAST_MTP="0",GO2_FAST_MEM="",GO2_FAST_TP="",
                      GO2_RMPAD_NOW="1")
    reason="complete"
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
                for attempt in range(4):
                    device="gpu" if attempt==0 else "cpu"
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
                    if state!="memory_environment":
                        raise RuntimeError(f"{name}: {state}; no permitted fix established")
                if not passed:
                    raise RuntimeError(f"{name}: exhausted permitted memory recovery attempts")
                runtime.stamp("RMPAD_NOW_GROUP_DONE "+name)
        except Exception as error:
            reason=str(error)
            raise
        finally:
            for proc,marker in list(runtime.RUNNING.values()):
                runtime.kill(proc,marker)
            runtime.stop_service("retrieve")
            runtime.require_idle(initial,"rmpad-now-final")
            (root/"logs/RMPAD_FORMAL_EXIT.json").write_text(json.dumps({"reason":reason,"job":runtime.state()})+"\n")

if __name__=="__main__":
    main()
