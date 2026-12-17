import os,fcntl,sys,time,json
from pathlib import Path
import resume as rt
base=Path.cwd()
directory=base/'staging/master_plan_v1'
method,size,trial,rows,mem=sys.argv[1:]
assert method in ('GRPO','CW-GRPO','EG-GRPO','GiGPO') and size in ('4B','9B')
assert (method,size,trial) in (('EG-GRPO','4B','eg-d'),('GiGPO','4B','gi-effect'))
assert rows in ('4096','2048')
for engine in ('GRPO','GiGPO'):
    path=directory/f'{engine}-4B-stop.json'
    pf=json.loads(path.read_text())
    assert pf['count']==8 and pf['truncations']==0
    assert pf['old'][0]['mean']<=.03 and pf['old'][0]['p95']<=.15
    r=pf['rollout'][0]
    assert r['position']['misaligned_tokens']==0 and r['native_ids']==r['matched_ids']
with rt.LOCK.open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert rt.state().startswith("227951 RUNNING ")
    initial=rt.gpu_memory()
    assert max(initial.values())<=16,initial
    run=str(int(time.time()))
    name=method+"-"+size
    judge=method in ('CW-GRPO','EG-GRPO')
    if method=='GiGPO': assert (directory/"GI_READY").is_file()
    label="master-v1/bench/"+trial
    os.environ.update(GO2_PAGED_RETRIEVAL="1",GO2_PARSE="native",GO2_FAST_PROFILE=label,
                    GO2_FAST_FINAL="1",GO2_REMOVE_PADDING="1",GO2_RMPAD_NOW="1",
                    GO2_FAST_OFFLOAD="baseline",GO2_NO_OFFLOAD="0",GO2_FAST_MTP="0",
                    GO2_DYNAMIC_BATCH="0",GO2_FAST_TP="",GO2_FAST_GRAPH="0",
                    GO2_FAST_EXPORT=method if size=="4B" and trial=="eg-d" else "",
                    GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
                    GO2_GI_MEM_TRACE="0",GO2_LOGIT_CHUNK_OVERRIDE=rows,GO2_FAST_MEM=mem)
    log=base/"logs/retrieve.raw"
    if log.is_file(): log.rename(base/"logs"/("retrieve-before-"+run+".raw"))
    try:
        rt.start_service("retrieve","gpu")
        rt.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
        driver=rt.BASE/"envs/retrieval_e5_20261211/bin/python"
        rt.cpu(driver,base/"code/retrieval_paging_smoke.py",directory/("PAGING-"+run+".json"))
        if judge:
            assert method=="CW-GRPO" or (directory/"EG_READY").is_file()
            prior=base/'logs/judge.raw'
            if prior.exists(): prior.rename(base/'logs'/('judge-before-'+run+'.raw'))
            rt.start_service("judge",rt.PORT)
            rt.health(f"http://127.0.0.1:{rt.PORT}/v1/models","judge",1500)
            if method=="EG-GRPO" and not (directory/"EG_JUDGE_OFF/OUTCOME_OFF.json").exists():
                import subprocess
                subprocess.run(rt.SRUN+["--gres=none","-c2","bash",str(directory/"EG_JUDGE_OFF/eg_next.sh"),str(rt.PORT)],check=True)
        if not rt.measure(name,"cw","speed" if method=="GRPO" else method,size,"four" if not judge else "two",rt.gpu_memory()):
            raise RuntimeError("benchmark failed "+name)
    finally:
        for process, marker in list(rt.RUNNING.values()): rt.kill(process,marker)
        rt.stop_service("judge")
        rt.stop_service("retrieve")
        rt.require_idle(initial,"bench-"+run)
        rt.stamp("BENCH_EXIT "+run)
