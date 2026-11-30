"""Drive the two smoke arms, then the selected R41 production service."""
from datetime import datetime, timezone
import json
import shlex
import subprocess
import sys
from time import monotonic,sleep

from client_relay_r41 import CONTROL, REMOTE, SSH
from freeze_r41 import ROOT
from prepare_v12 import read,write

WRAPPER='/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/resident-4gpu-pool-20261129/with_four_gpus.sh'
JOB='205054'
STATE=ROOT/'R41_SPEED_STATE.json'
SMOKE=ROOT/'MTP_SMOKE'


def remote(cmd,check=True,timeout=25):
    return subprocess.run([*SSH,cmd],capture_output=True,text=True,encoding='utf-8',errors='replace',check=check,timeout=timeout)


def active():
    return {s.strip() for s in remote(f"squeue --steps -h -j {JOB} -o '%i'").stdout.splitlines() if s.strip()}


def location(mode):
    assert mode in ('base','mtp','fallback')
    return REMOTE+'/speed-'+mode


def launch(mode):
    root=location(mode)
    flag='mtp' if mode=='mtp' else 'base'
    assert active()=={JOB+'.batch'}
    cmd=(f'umask 077; mkdir {root} && '
         f'(nohup srun --jobid={JOB} --overlap --exact --gres=gpu:4 -N1 -n1 -c24 '
         f'bash {WRAPPER} bash {CONTROL}/serve_speed_r41.sh {root} {flag} '
         f'</dev/null >{root}/step.log 2>&1 &)')
    remote(cmd)
    print(f'Launched {mode} service in allocation {JOB}',flush=True)


def wait_ready(mode):
    root=location(mode)
    limit=monotonic()+900
    while monotonic()<limit:
        state=active()
        result=remote(f'test -s {root}/runtime/RESIDENT_READY_R41.json && cat {root}/runtime/RESIDENT_READY_R41.json',check=False)
        if result.returncode==0:
            receipt=json.loads(result.stdout)
            if receipt['job']+'.'+str(receipt['step']) not in state:
                raise RuntimeError('Stale service readiness receipt.')
            assert len(receipt['replicas'])==2 and all(x['context']==98304 and x['finish_reason']=='stop' for x in receipt['replicas'])
            write(SMOKE/f'READY_{mode}.json',receipt)
            return receipt
        if state=={JOB+'.batch'}:
            log=remote(f'tail -20 {root}/step.log',check=False).stdout
            if log.strip():
                raise RuntimeError('Service ended before readiness. '+log[-1500:])
        sleep(12)
    raise TimeoutError(f'{mode} service readiness timeout.')


def stop(mode,ready=None):
    root=location(mode)
    remote(f'touch {root}/STOP_R41')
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
    result=remote(f'cat {root}/runtime/GPU_IDLE_AFTER_R41.json',check=False)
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
    write(SMOKE/f'IDLE_{mode}.json',record)
    return record


def child(phase,mode):
    subprocess.run([sys.executable,'-B',str(ROOT/'fast_r41.py'),phase,mode],cwd=ROOT,check=True)


def gate(base,mtp):
    ratios={}
    same_batches=bool(base and mtp and base['cases'].keys()==mtp['cases'].keys() and len(mtp['cases'])==3)
    valid=same_batches and all(r['valid_json'] and r['steps_complete']
      and r.get('finish_reason')!='length' for arm in (base,mtp) for r in arm['cases'].values())
    if same_batches:
        for a,r in base['cases'].items():
            x=r.get('reasoning_tokens')
            y=mtp['cases'][a].get('reasoning_tokens')
            ratios[a]=y/x if x and y else None
    reasons=[]
    if not valid:
        reasons.append('Smoke JSON or complete step coverage gate failed')
    if not ratios or any(x is None or not 1/3<=x<=3 for x in ratios.values()):
        reasons.append('Smoke reasoning-token ratio fell outside [1/3,3]')
    acceptance=mtp.get('mtp_acceptance_rate') if mtp else None
    if acceptance is None or not .30<=acceptance<=1:
        reasons.append('MTP draft acceptance unavailable or below 30%')
    return dict(passed=not reasons,reasons=reasons,reasoning_token_ratio=ratios,
                mtp_acceptance_rate=acceptance,base=base,mtp=mtp,
                acceptance_gate_min=.30,reasoning_ratio_bounds=[1/3,3])


def epoch():
    return datetime.now(timezone.utc).isoformat()


def status(stage,**fields):
    write(STATE,dict(stage=stage,updated_utc=epoch(),**fields))


def main():
    SMOKE.mkdir(exist_ok=True)
    start_utc=epoch()
    begin=monotonic()
    status('base_smoke')
    base=wait_ready('base')
    try:
        child('smoke','base')
        base_result=read(SMOKE/'base'/'SUMMARY.json')
    finally:
        stop('base',base)
    status('mtp_smoke')
    launch('mtp')
    ready=None
    failure=None
    try:
        ready=wait_ready('mtp')
        child('smoke','mtp')
        mtp_result=read(SMOKE/'mtp'/'SUMMARY.json')
    except (OSError,subprocess.SubprocessError,RuntimeError) as e:
        failure=str(e)
        mtp_result=None
    verdict=gate(base_result,mtp_result)
    if failure:
        verdict['failure']=failure
    write(ROOT/'MTP_SMOKE_GATE.json',verdict)
    print(f'MTP smoke passed={verdict["passed"]} accepted={verdict["mtp_acceptance_rate"]}',flush=True)
    if verdict['passed']:
        mode='mtp'
    else:
        stop('mtp',ready)
        mode='fallback'
        status('boot_fallback')
        launch(mode)
        ready=wait_ready(mode)
    write(ROOT/'RESIDENT_READY_R41.json',ready|dict(mode=mode,mtp_enabled=mode=='mtp'))
    status('production',mode=mode,smoke_passed=verdict['passed'])
    try:
        child('production',mode)
    finally:
        idle=stop(mode,ready)
        write(ROOT/'GPU_IDLE_AFTER_R41.json',idle)
    report=read(ROOT/'QWEN27B_DONE_R41.json')
    write(ROOT/'R41_SPEED_RECEIPT.json',dict(started_utc=start_utc,completed_utc=epoch(),
          full_controller_wall_seconds=round(monotonic()-begin,3),reference_cases=90,
          reference_wall_seconds=4329.487,reference_cases_per_hour=90*3600/4329.487,
          production=report,mtp_smoke_gate=verdict,deepseek_requests=0,
          prior_configuration_receipts_archived=1,truth_contents_opened=False))
    status('completed',mode=mode,receipts=report['receipts'],gpu_idle=True)


if __name__=='__main__':
    main()

