import os,fcntl,sys,time,json
from pathlib import Path
base=Path.cwd()
sys.path.insert(0,str(base/'code'))
import resume as rt
q=base/'staging/master_plan_v1/eg_probe_v1'
variant=sys.argv[1]
assert variant in ('neutral','presence')
spawn=rt.spawn
def specific(cpu_count,log,script,*args,**kw):
    if script=='run_case.sh':script=str(q/'code'/script)
    return spawn(cpu_count,log,script,*args,**kw)
rt.spawn=specific
with rt.LOCK.open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert rt.state().startswith("227951 RUNNING ")
    initial=rt.gpu_memory()
    assert max(initial.values())<=16,initial
    run=str(int(time.time()))
    label="master-v1/bench/eg-audit-"+variant
    os.environ.update(GO2_PAGED_RETRIEVAL="1",GO2_PARSE="native",GO2_FAST_PROFILE=label,
                    GO2_FAST_FINAL="1",GO2_REMOVE_PADDING="1",GO2_RMPAD_NOW="1",
                    GO2_FAST_OFFLOAD="baseline",GO2_NO_OFFLOAD="0",GO2_FAST_MTP="0",
                    GO2_DYNAMIC_BATCH="0",GO2_FAST_TP="",GO2_FAST_GRAPH="0",
                    GO2_FAST_EXPORT="",GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
                    GO2_GI_MEM_TRACE="0",GO2_LOGIT_CHUNK_OVERRIDE="4096",GO2_FAST_MEM="0.3")
    log=base/"logs/retrieve.raw"
    if log.is_file():log.rename(base/"logs"/("retrieve-before-"+run+".raw"))
    try:
        rt.start_service("retrieve","gpu")
        rt.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
        rt.warm_retrieval()
        if not rt.measure("EG-GRPO-4B","cw","EG-GRPO","4B","two",rt.gpu_memory(),gate_only=True):
            raise RuntimeError("EG preflight failed "+variant)
    finally:
        for process, marker in list(rt.RUNNING.values()):rt.kill(process,marker)
        rt.stop_service("retrieve")
        rt.require_idle(initial,"eg-audit-"+run)
        rt.stamp("EG_PREFLIGHT_EXIT "+run+" "+str(rt.gpu_memory()))
