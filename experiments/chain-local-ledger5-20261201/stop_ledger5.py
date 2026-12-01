from pathlib import Path
from time import sleep
import json,shlex
import service_backend as b
from service_backend import read,write
ROOT=Path(__file__).resolve().parent

def idle_samples(relay):
    keys=('num_requests_running','num_requests_waiting','generation_tokens_total','request_success_total')
    samples=[]
    for i in range(2):
        samples.append([{k:r[k] for k in keys} for r in [relay.request(url+'/metrics',timeout=10) for url in b.ENDPOINTS]])
        if i==0:sleep(4)
    assert samples[0]==samples[1] and all(r['num_requests_running']==r['num_requests_waiting']==0 for r in samples[-1])
    return samples

def main():
    if b.SERVICE_STEP in b.active_steps():
        try:
            with b.Relay('speed-mtp/runtime') as relay:write(ROOT/'IDLE_BEFORE_STOP.json',idle_samples(relay))
        except Exception as exc:
            write(ROOT/'STOP_METRICS_ERROR.json',dict(error_type=type(exc).__name__))
        finally:
            b.remote(f'touch {shlex.quote(b.LOCATION+"/STOP_R46")}')
        for _ in range(45):
            if b.SERVICE_STEP not in b.active_steps():break
            sleep(3)
        else:raise RuntimeError('Model step still active')
    rr=shlex.quote(b.LOCATION+'/runtime')
    receipt=json.loads(b.remote(f'cat {rr}/GPU_IDLE_AFTER_R46.json').stdout)
    before={int(x.split(',')[0]):int(x.split(',')[-1]) for x in b.remote(f'cat {rr}/GPU_BEFORE.csv').stdout.splitlines()}
    after={int(x[0]):int(x[-1]) for x in receipt['hardware']}
    assert receipt['model_stopped'] and receipt['four_idle'] and receipt['allocation']==b.JOB
    assert f"{receipt['allocation']}.{receipt['step']}"==b.SERVICE_STEP
    assert before==after and len(after)==4
    current=b.remote(f'squeue -h -j {b.JOB} -o "%i %T %N %e"').stdout.strip()
    assert current.startswith(f'{b.JOB} RUNNING ')
    write(ROOT/'GPU_IDLE_AFTER_LEDGER5.json',dict(receipt,prior_mib=before,after_mib=after,matches_idle_baseline=True,gpu_compute_processes=0,allocation_live=current))
    print('Model stopped; four-card idle readings verified:',list(after.values()),flush=True)

if __name__=='__main__':main()
