import os,fcntl,sys,time
from pathlib import Path
import resume as rt
base=Path.cwd()
with rt.LOCK.open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert rt.state().startswith("227951 RUNNING ")
    initial=rt.gpu_memory()
    assert max(initial.values())<=16,initial
    run=str(int(time.time()))
    label="master-v1/stop"
    os.environ.update(GO2_PAGED_RETRIEVAL="0",GO2_PARSE="native",GO2_FAST_PROFILE=label,
                    GO2_FAST_FINAL="1",GO2_REMOVE_PADDING="1",GO2_RMPAD_NOW="1",
                    GO2_FAST_OFFLOAD="baseline",GO2_NO_OFFLOAD="0",GO2_FAST_MTP="0",
                    GO2_DYNAMIC_BATCH="0",GO2_FAST_TP="",GO2_FAST_GRAPH="0",
                    GO2_FAST_EXPORT="",GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
                    GO2_GI_MEM_TRACE="0")
    log=base/"logs/retrieve.raw"
    if log.is_file(): log.rename(base/"logs"/("retrieve-before-"+run+".raw"))
    try:
        rt.start_service("retrieve","gpu")
        rt.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
        rt.warm_retrieval()
        for engine in sys.argv[1:]:
            assert engine in ("cw","gi")
            name="GRPO-4B" if engine=="cw" else "GiGPO-4B"
            os.environ.update(GO2_LOGIT_CHUNK_OVERRIDE="256" if engine=="cw" else "0", GO2_FAST_MEM="")
            if not rt.measure(name,engine,"speed","4B","four",rt.gpu_memory(),gate_only=True):
                raise RuntimeError("preflight failed "+engine)
    finally:
        for process, marker in list(rt.RUNNING.values()): rt.kill(process,marker)
        rt.stop_service("retrieve")
        rt.require_idle(initial,"stop-"+run)
        rt.stamp("STOP_PREFLIGHT_EXIT "+run)
