"""Run the native-parser sampling-memory comparison in the existing allocation."""
import fcntl
import json
import os
from pathlib import Path
import sys

import resume as runtime

root = Path.cwd()
plans = {"gi4": ("GiGPO-4B","gi","4B","baseline", "0"),
         "gi9": ("GiGPO-9B","gi","9B","baseline", "256"),
         "cw4": ("CW-GRPO-base-4B","cw","4B","baseline", "256"),
         "cw9": ("CW-GRPO-base-9B","cw","9B","baseline", "256")}

def main():
    family, *limits = sys.argv[1:]
    paged = family=="cw4-paged"
    recovery = family=="gi9-both"
    family_key = "cw4" if paged else "gi9" if recovery else family
    name, engine, size, offload, tiles = plans[family_key]
    if recovery:
        offload="both"
    label="04-gi9b-param-optimizer" if recovery else "02-memory"
    profiles = [(f"{label}-{round(float(limit)*100):02d}"+("-paged-retrieval" if paged else ""),limit)
                for limit in limits]
    os.environ["GO2_PAGED_RETRIEVAL"]=str(int(paged))
    reason = "complete"
    with runtime.LOCK.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert runtime.state().startswith("227951 RUNNING ")
        initial = runtime.gpu_memory()
        if any(usage>16 for usage in initial.values()):
            raise RuntimeError(f"GPU ownership verification failed: {initial}")
        runtime.stamp(f"NATIVE_MEMORY_BEGIN {family} {limits!r}")
        try:
            runtime.start_service("retrieve","gpu")
            runtime.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            if paged:
                python=runtime.BASE/"envs/retrieval_e5_20261211/bin/python"
                run=runtime.cpu(python,root/"code/retrieval_paging_smoke.py",root/"proof/GPU_RETRIEVAL_PAGING_SMOKE.json")
                runtime.stamp("NATIVE_PAGING_SMOKE "+run.stdout.strip())
            else:
                runtime.warm_retrieval()
            for profile, ratio in profiles:
                os.environ.update(GO2_PARSE="native",GO2_FAST_PROFILE="fast-final-native/"+profile,
                    GO2_FAST_FINAL="1",GO2_REMOVE_PADDING="1",GO2_RMPAD_NOW="1",
                    GO2_FAST_OFFLOAD=offload,GO2_NO_OFFLOAD="0",GO2_FAST_MEM=ratio,GO2_FAST_MTP="0",
                    GO2_DYNAMIC_BATCH="0",GO2_FAST_TP="",GO2_FAST_GRAPH="0",
                    GO2_FAST_EXPORT="",GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
                    GO2_GI_MEM_TRACE=str(int(engine=="gi" and size=="9B")),GO2_LOGIT_CHUNK_OVERRIDE=tiles)
                runtime.measure(name,engine,"speed",size,"four",runtime.gpu_memory())
        except Exception as error:
            reason=str(error)
            runtime.stamp("NATIVE_MEMORY_STOP "+reason)
            raise
        finally:
            try:
                for process, marker in list(runtime.RUNNING.values()):
                    runtime.kill(process,marker)
                runtime.stop_service("retrieve")
                log=root/"logs/retrieve.raw"
                if log.is_file():
                    log.rename(root/"logs"/f"native-retrieve-{family}.raw")
                runtime.require_idle(initial,"native-memory-"+family)
            except Exception as error:
                reason=f"{reason}, teardown: {error}"
                raise
            finally:
                (root/"logs"/f"NATIVE_MEMORY_EXIT_{family}.json").write_text(
                    json.dumps({"reason":reason,"parse":"native","family":family,"ratios":limits,
                                "job":runtime.state()})+"\n")

if __name__=="__main__":
    main()
