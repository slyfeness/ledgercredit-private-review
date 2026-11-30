"""Drive the two smoke arms, then the selected R41 production service."""
from datetime import datetime, timezone
import json
import shlex
import subprocess
import sys
from time import monotonic,sleep

from client_relay_r451 import CONTROL, REMOTE, SSH
from run_r451 import ROOT
from prepare_v12 import read,write

WRAPPER='/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/resident-4gpu-pool-20261129/with_four_gpus.sh'
JOB='205054'
STATE=ROOT/'R451_SPEED_STATE.json'
RECEIPTS=ROOT/'SERVICE_RECEIPTS'


def remote(cmd,check=True,timeout=25):
    return subprocess.run([*SSH,cmd],capture_output=True,text=True,encoding='utf-8',errors='replace',check=check,timeout=timeout)


def active():
    return {s.strip() for s in remote(f"squeue --steps -h -j {JOB} -o '%i'").stdout.splitlines() if s.strip()}


def location(mode):
    assert mode in ('mtp','controls')
    return REMOTE+'/speed-'+mode


def launch(mode):
    root=location(mode)
    flag='mtp'
    assert active()=={JOB+'.batch'}
    cmd=(f'umask 077; mkdir {root} && '
         f'(nohup srun --jobid={JOB} --overlap --exact --gres=gpu:4 -N1 -n1 -c24 '
         f'bash {WRAPPER} bash {CONTROL}/serve_r451.sh {root} {flag} '
         f'</dev/null >{root}/step.log 2>&1 &)')
    remote(cmd)
    print(f'Launched {mode} service in allocation {JOB}',flush=True)


def wait_ready(mode):
    root=location(mode)
    limit=monotonic()+900
    while monotonic()<limit:
        state=active()
        result=remote(f'test -s {root}/runtime/RESIDENT_READY_R451.json && cat {root}/runtime/RESIDENT_READY_R451.json',check=False)
        if result.returncode==0:
            receipt=json.loads(result.stdout)
            if receipt['job']+'.'+str(receipt['step']) not in state:
                raise RuntimeError('Stale service readiness receipt.')
            assert len(receipt['replicas'])==2 and all(x['context']==98304 and x['finish_reason']=='stop' for x in receipt['replicas'])
            write(RECEIPTS/f'READY_{mode}.json',receipt)
            return receipt
        if state=={JOB+'.batch'}:
            log=remote(f'tail -20 {root}/step.log',check=False).stdout
            if log.strip():
                raise RuntimeError('Service ended before readiness. '+log[-1500:])
        sleep(12)
    raise TimeoutError(f'{mode} service readiness timeout.')


def stop(mode,ready=None):
    root=location(mode)
    remote(f'touch {root}/STOP_R451')
    step=ready['job']+'.'+str(ready['step']) if ready else None
    for _ in range(25):
        if active()=={JOB+'.batch'}:
            break
        sleep(3)
    else:
        if step and step in active():
            remote(f'scancel --signal=TERM {step}')
        for _ in range(20):
            if active()=={JOB+'.batch'}:
                break
            sleep(3)
        else:
            raise RuntimeError('Service steps still present after cleanup.')
    result=remote(f'cat {root}/runtime/GPU_IDLE_AFTER_R451.json',check=False)
    if result.returncode==0:
        record=json.loads(result.stdout)
    else:
        probe=('nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,name,memory.total,memory.used '
               '--format=csv,noheader,nounits; test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" '
               '--query-compute-apps=pid --format=csv,noheader,nounits)"')
        scan=remote(f'srun --jobid={JOB} --overlap --exact --gres=gpu:4 -N1 -n1 -c1 bash {WRAPPER} '
                    f'bash -c {shlex.quote(probe)}')
        rows=[x.split(',') for x in scan.stdout.splitlines() if ',' in x]
        record=dict(allocation=JOB,step=str(ready['step']) if ready else None,model_stopped=True,four_idle=True,
                    hardware=rows,audit='independent Slurm GPU probe')
    assert record['allocation']==JOB and record['four_idle'] and record['model_stopped']
    assert len(record['hardware'])==4 and all(len(x)==4 and int(x[-1])==0 for x in record['hardware'])
    write(RECEIPTS/f'IDLE_{mode}.json',record)
    return record


def epoch():
    return datetime.now(timezone.utc).isoformat()


def status(stage,**fields):
    write(STATE,dict(stage=stage,updated_utc=epoch(),**fields))

def main():
    from run_r451 import verify
    assert len(verify())==6
    RECEIPTS.mkdir(exist_ok=True)
    start=epoch()
    before=monotonic()
    status('starting_mtp')
    launch('mtp')
    ready=None
    try:
        ready=wait_ready('mtp')
        write(ROOT/'RESIDENT_READY_R451.json',ready|dict(mtp_enabled=True))
        status('template_smoke',mode='mtp',step=ready['step'])
        subprocess.run([sys.executable,'-B',str(ROOT/'smoke_arms_r451.py')],cwd=ROOT,check=True)
        status('production',mode='mtp',step=ready['step'])
        subprocess.run([sys.executable,'-B',str(ROOT/'fast_r451.py')],cwd=ROOT,check=True)
    finally:
        idle=stop('mtp',ready)
        write(ROOT/'GPU_IDLE_AFTER_R451.json',idle)
    observed=read(ROOT/'QWEN27B_DONE_R451.json')
    write(ROOT/'R451_SPEED_RECEIPT.json',dict(started_utc=start,completed_utc=epoch(),
          full_controller_wall_seconds=round(monotonic()-before,3),production=observed,
          external_calls=0))
    status('completed',mode='mtp',receipts=observed['receipts'],gpu_idle=True)


if __name__=='__main__':
    main()
