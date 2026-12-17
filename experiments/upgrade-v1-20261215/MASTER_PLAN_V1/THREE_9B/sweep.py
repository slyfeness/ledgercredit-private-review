"""Reuse exactly one paged Flat service across explicitly released two-step trials.
No Judge and no autonomous configuration choices. Training remains synchronous.
"""
import os,sys,time,fcntl,json
from pathlib import Path
import resume as rt
base=Path.cwd()
out=base/'staging/master_plan_v1/THREE_9B'
here=out/'cycle'
run=str(int(time.time()))
original=rt.spawn
def observed(cpu_count,log,script,*a,**kw):
    if script=='run_case.sh':script=str(here/'run_case_detail.sh')
    return original(cpu_count,log,script,*a,**kw)
rt.spawn=observed
def process(profile):
    size,mem,mtp=profile.split('-')
    assert profile in ('4B-30-0','9B-50-0')
    trial='cycle-speed'+profile
    label='master-v1/bench/'+trial
    case=base/'cases/fast'/label/('GRPO-'+size)/'attempt-1'
    assert not case.exists()
    os.environ.update(GO2_FAST_PROFILE=label,GO2_FAST_MTP=mtp,GO2_FAST_OFFLOAD=('none' if profile=='4B-30-0' else 'baseline'),GO2_FAST_MEM='0.'+mem)
    rt.stamp('PROFILE '+profile)
    if not rt.measure('GRPO-'+size,'cw','speed',size,'four',init):
        raise RuntimeError('test aborted '+trial)
    metrics=[json.loads(x) for x in (case/'metrics.jsonl').read_text().splitlines()]
    receipts=[json.loads(x) for x in (case/'rollout-receipts.jsonl').read_text().splitlines()]
    assert len(metrics)==len(receipts)==2
    for a,b in zip(metrics,receipts):
        assert a['matched_ids']==a['total_ids']==b['native_ids']==b['matched_ids']
        assert not b['position']['misaligned_tokens']
        assert a['logprob']['mean']<=.03 and a['logprob']['p95']<=.15
    rt.stamp('WAIT_FOR_REVIEW '+trial)
    for _ in range(300):
        if (case/'END_SWEEP').is_file():return None
        decision=case/'NEXT_SWEEP'
        if decision.is_file():return decision.read_text().strip()
        time.sleep(2)
    return None
with rt.LOCK.open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert rt.state().startswith("227951 RUNNING ")
    initial=rt.gpu_memory()
    assert max(initial.values())<=16,initial
    os.environ.update(GO2_PAGED_RETRIEVAL="1",GO2_PARSE="native",
        GO2_FAST_FINAL="1",GO2_REMOVE_PADDING="1",GO2_RMPAD_NOW="1",
        GO2_FAST_OFFLOAD="baseline",GO2_NO_OFFLOAD="0",GO2_DYNAMIC_BATCH="0",
        GO2_FAST_TP="",GO2_FAST_GRAPH="0",GO2_FAST_EXPORT="Three9",
        GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
        GO2_GI_MEM_TRACE="0",GO2_LOGIT_CHUNK_OVERRIDE='4096',BENCH_OVERLAY=str(here))
    log=base/"logs/retrieve.raw"
    if log.is_file():log.rename(base/"logs"/("retrieve-before-"+run+".raw"))
    try:
        rt.start_service("retrieve","gpu")
        rt.health("http://127.0.0.1:8000/openapi.json","retrieve",1200)
        driver=rt.BASE/"envs/retrieval_e5_20261211/bin/python"
        rt.cpu(driver,base/"code/retrieval_paging_smoke.py",out.parent/("PAGING-"+run+".json"))
        init=rt.gpu_memory()
        profile=sys.argv[1]
        while profile:
            profile=process(profile)
            if profile:
                rt.cpu(driver,'-c',"from retrieval_residency import set_residency; set_residency(True)")
    finally:
        for process,marker in list(rt.RUNNING.values()):rt.kill(process,marker)
        rt.stop_service('retrieve')
        rt.require_idle(initial,'sweep-'+run)
        rt.stamp('CYCLE_EXIT '+run)
