"""Benchmark a 4-rank policy and a time-shared TP2 Judge without world-size changes."""
from pathlib import Path
import os,sys,time,threading,subprocess,traceback,fcntl,json
import resume as rt
base=Path.cwd()
directory=base/'staging/master_plan_v1'
Y=directory/'THREE_9B'
here=Path(__file__).resolve().parent
trial,method,size,mode,mem,mtp,rows=sys.argv[1:]
assert trial.startswith('cycle-') and trial.replace('-','').isalnum()
assert method in ('GRPO','GiGPO','CW-GRPO','EG-GRPO') and size in ('4B','9B')
assert mode in ('sleep','cold','off') and (mode=='off')==(method in ('GRPO','GiGPO'))
assert rows in ('4096','2048') and mtp in ('0','1') and .3<=float(mem)<=.6
label='master-v1/bench/'+trial
name=method+'-'+size
run=str(int(time.time()))
ctrl=Y/'private'/run
ctrl.mkdir(mode=0o700)
(ctrl/'sibling').mkdir(mode=0o700)
original=rt.spawn
def observed(cpu_count,log,script,*a,**kw):
    if script=='run_case.sh':script=str(here/'run_case_detail.sh')
    elif script=='services.sh' and a[0]=='judge' and mode=='sleep':script=str(here/'services.sh')
    return original(cpu_count,log,script,*a,**kw)
rt.spawn=observed
def event(case,record):
    with (case/'cycle.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
    rt.stamp('CYCLE '+str(record))
def local(*argv):
    proc=subprocess.Popen(rt.SRUN+['--gres=none','-c1','python3',str(here/'nodecpu.py'),*map(str,argv)],stdout=subprocess.PIPE,text=True)
    while True:
        try:output,_=proc.communicate(timeout=40);break
        except subprocess.TimeoutExpired:continue
    if proc.returncode:raise RuntimeError('temporary Judge control failed')
    return output.strip()
def switch(case,op,i):
    from concurrent.futures import ThreadPoolExecutor
    before=rt.gpu_memory()
    start=time.monotonic()
    with ThreadPoolExecutor(2) as pool:
        futures=[pool.submit(local,op,folder,port,i) for folder,port in [(ctrl,rt.PORT),(ctrl/'sibling',18614)]]
        data=[json.loads(f.result()) for f in futures]
    assert all(info['op']==op and info['now']==(op=='sleep') for info in data)
    event(case,dict(step=i,op=op,wall=time.monotonic()-start,before=before,after=rt.gpu_memory(),replicas=data))
def start(case,i):
    for actor in ['judge','sibling']:
        prior=rt.LOGS/(actor+'.raw')
        if prior.exists():prior.rename(rt.LOGS/f'{actor}-before-{run}-{i}.raw')
        m=rt.LOGS/(actor+'.STEP')
        if m.exists():
            assert not rt.active_step(rt.owned_step(m))
            m.unlink()
    before=rt.gpu_memory()
    t=time.monotonic()
    rt.start_service("judge",rt.PORT)
    rt.SERVICES["sibling"]=(rt.spawn(4,rt.LOGS/'sibling.raw',here/'second.sh','judge',18614),rt.LOGS/'sibling.STEP')
    for actor,port in [('judge',rt.PORT),('sibling',18614)]:
        rt.health(f"http://127.0.0.1:{port}/v1/models",actor,1500)
    event(case,dict(step=i,op='load',seconds=time.monotonic()-t,before=before,after=rt.gpu_memory()))
def serve():
    try:
        for i in (1,2):
            while not done.is_set():
                d=nextcase
                marker=f'turn-{i}-'
                if local("wait",d,marker+'request')=='ready':break
            else:return
            if i==1 or mode=='cold':start(d,i)
            else:switch(d,'wake',i)
            sid=rt.owned_step(rt.SERVICES["judge"][1])
            local('flag',d,marker+'ready',sid)
            while local('wait',d,marker+'scored')!='ready':
                if done.wait(.4):return
                if any(rt.SERVICES[n][0].poll() is not None for n in ('sibling','judge')):raise RuntimeError('lost temporary Judge')
            if mode=='sleep':
                switch(d,'sleep',i)
            else:
                t=time.monotonic()
                rt.stop_service('judge')
                assert not rt.active_step(sid)
                event(d,dict(op='close',step=i,seconds=time.monotonic()-t,after=rt.gpu_memory()))
            local('flag',d,marker+'released',sid)
        while not done.wait(1):pass
        if evidence:
            while True:
                if (d/'metrics.jsonl').exists() and len((d/'metrics.jsonl').read_text().splitlines())==2:break
                if done.wait(1):return
            while not done.wait(.5):pass
            if mode=='sleep':switch(d,'wake',3)
            else:start(d,3)
            if not (directory/'EG_JUDGE_OFF/OUTCOME_OFF.json').exists():replay(directory/'EG_JUDGE_OFF/eg_next.sh')
            replay(here/'ev9.sh',d/'before-1')
    except Exception as e:
        failed.append(e);traceback.print_exc()
        if 'd' in locals():(d/'SERVICE_ERROR').touch()
    finally:
        rt.stop_service('sibling')
        rt.stop_service('judge')
def replay(script,*extra):
    task=subprocess.Popen(rt.SRUN+['--gres=none','-c2','bash',str(script),str(rt.PORT),*map(str,extra)])
    while True:
        try:
            rc=task.wait(timeout=30)
            if rc:raise RuntimeError(f'{script.name} exited with {rc}')
            break
        except subprocess.TimeoutExpired:pass
parent=base/'cases/fast'/label/name
nextcase=parent/f"attempt-{len(list(parent.glob('attempt-*')))+1}"
evidence=method=='EG-GRPO' and size=='9B' and not (Y/'ev/OFF.json').is_file()
done=threading.Event()
failed=[]
with rt.LOCK.open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert rt.state().startswith("227951 RUNNING ")
    initial=rt.gpu_memory()
    assert max(initial.values())<=16,initial
    os.environ.update(GO2_PAGED_RETRIEVAL="1",GO2_PARSE="native",GO2_FAST_PROFILE=label,
                    GO2_FAST_FINAL="1",GO2_REMOVE_PADDING="1",GO2_RMPAD_NOW="1",
                    GO2_FAST_OFFLOAD="baseline",GO2_NO_OFFLOAD="0",GO2_FAST_MTP=mtp,
                    GO2_DYNAMIC_BATCH="0",GO2_FAST_TP="",GO2_FAST_GRAPH="0",
                    GO2_FAST_EXPORT="GiB" if method=='GiGPO' else "Three9",
                    GO2_FAST_EXPORT_ONLY="0",GO2_RETRIEVAL_DEVICE="gpu",
                    GO2_GI_MEM_TRACE="0",GO2_LOGIT_CHUNK_OVERRIDE=rows,GO2_FAST_MEM=mem,
                    BENCH_CONTROL=str(ctrl),BENCH_OVERLAY=str(here))
    log=base/"logs/retrieve.raw"
    if log.is_file(): log.rename(base/"logs"/("retrieve-before-"+run+".raw"))
    thread=None
    try:
        rt.start_service("retrieve","gpu")
        rt.health("http://127.0.0.1:8000/openapi.json","retrieve",1200)
        driver=rt.BASE/"envs/retrieval_e5_20261211/bin/python"
        rt.cpu(driver,base/"code/retrieval_paging_smoke.py",directory/("PAGING-"+run+".json"))
        init=rt.gpu_memory()
        if mode!='off':
            thread=threading.Thread(target=serve)
            thread.start()
        ok=rt.measure(name,'cw','speed' if method=='GRPO' else method,size,'four',init)
        if not ok:raise RuntimeError('case failed')
    finally:
        done.set()
        for process, marker in list(rt.RUNNING.values()): rt.kill(process,marker)
        if thread:
            while thread.is_alive():thread.join(timeout=10)
        rt.stop_service('judge')
        rt.stop_service('retrieve')
        rt.require_idle(initial,'cycle-'+run)
        rt.stamp('CYCLE_EXIT '+run)
    if failed:raise failed[0]
