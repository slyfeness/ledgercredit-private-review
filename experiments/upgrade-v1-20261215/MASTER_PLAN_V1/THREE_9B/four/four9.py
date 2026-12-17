import os,fcntl,sys,time,json
from pathlib import Path
import resume as rt
base=Path.cwd()
directory=base/'staging/master_plan_v1'
import subprocess
original=rt.spawn
def observed(cpu_count,log,script,*a,**kw):
    if script=='run_case.sh':script=str(directory/'THREE_9B/four/run_case_detail.sh')
    return original(cpu_count,log,script,*a,**kw)
rt.spawn=observed
method,size,trial,rows,mem='CW-GRPO','9B','cw9four',sys.argv[1],sys.argv[2]
assert rows in ('4096','2048')
assert (directory/'EG_READY').is_file()
def four_gpu(name,baseline):
    import threading,traceback
    case=base/'cases/fast'/label/name
    done=threading.Event()
    failed=[]
    def serve():
        try:
            for i in (1,2):
                while not done.is_set():
                    attempts=sorted(case.glob('attempt-*'))
                    if attempts:
                        d=attempts[-1]
                        marker=f'turn-{i}-'
                        if (d/(marker+'request')).is_file() and not (d/(marker+'ready')).exists():break
                    done.wait(.5)
                else:return
                prior=base/'logs/judge.raw'
                if prior.exists():prior.rename(base/'logs'/f'judge-before-{run}-{i}.raw')
                original_mem=rt.gpu_memory()
                rt.stamp(f'JUDGE_START step={i} memory={original_mem}')
                rt.start_service("judge",rt.PORT)
                rt.health(f"http://127.0.0.1:{rt.PORT}/v1/models","judge",1500)
                sid=rt.owned_step(rt.SERVICES["judge"][1])
                (d/(marker+'ready')).write_text(sid)
                while not (d/(marker+'scored')).is_file():
                    if done.wait(.4):return
                    if rt.SERVICES['judge'][0].poll() is not None:raise RuntimeError('temporary Judge exited early')
                rt.stop_service('judge')
                rt.require_idle(original_mem,'cw-four-'+run+'-'+str(i),allowance=128)
                after=rt.gpu_memory()
                assert not rt.active_step(sid)
                (d/(marker+'released')).write_text(json.dumps(dict(step=sid,before=original_mem,after=after)))
                rt.stamp(f'JUDGE_RELEASED {i} memory={after}')
        except Exception as e:
            traceback.print_exc()
            failed.append(e)
            if 'd' in locals():(d/'SERVICE_ERROR').touch()
        finally:rt.stop_service("judge")
    thread=threading.Thread(target=serve)
    thread.start()
    try:
        ok=rt.measure(name,"cw","CW-GRPO","9B","four",baseline)
    finally:
        done.set()
        while thread.is_alive():thread.join(timeout=10)
    if failed:raise failed[0]
    if not ok:raise RuntimeError('four-card case failed')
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
                    GO2_FAST_EXPORT="Three9",
                    GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
                    GO2_GI_MEM_TRACE="0",GO2_LOGIT_CHUNK_OVERRIDE=rows,GO2_FAST_MEM=mem)
    log=base/"logs/retrieve.raw"
    if log.is_file(): log.rename(base/"logs"/("retrieve-before-"+run+".raw"))
    try:
        rt.start_service("retrieve","gpu")
        rt.health("http://127.0.0.1:8000/openapi.json","retrieve",1200)
        driver=rt.BASE/"envs/retrieval_e5_20261211/bin/python"
        rt.cpu(driver,base/"code/retrieval_paging_smoke.py",directory/("PAGING-"+run+".json"))
        four_gpu(name,rt.gpu_memory())
    finally:
        for process, marker in list(rt.RUNNING.values()): rt.kill(process,marker)
        rt.stop_service("judge")
        rt.stop_service("retrieve")
        rt.require_idle(initial,"bench-"+run)
        rt.stamp("BENCH_EXIT "+run)
