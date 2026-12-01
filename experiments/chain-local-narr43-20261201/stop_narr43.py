from time import sleep
import shlex

from run_narr43 import ROOT, b, idle_samples
from service_backend import read, write


def main():
    assert read(ROOT/'RUN_DONE.json')['service_step'] == b.SERVICE_STEP
    if b.SERVICE_STEP in b.active_steps():
        with b.Relay('speed-mtp/runtime') as relay:
            write(ROOT/'IDLE_BEFORE_STOP.json',idle_samples(relay))
        b.remote(f'touch {shlex.quote(b.LOCATION + "/STOP_R46")}')
        for _ in range(30):
            if b.SERVICE_STEP not in b.active_steps():
                break
            sleep(3)
        else:
            raise RuntimeError(f'Model step {b.SERVICE_STEP} is still active')
    root = shlex.quote(b.LOCATION+'/runtime')
    from json import loads
    receipt = loads(b.remote(f'cat {root}/GPU_IDLE_AFTER_R46.json').stdout)
    before = b.remote(f'cat {root}/GPU_BEFORE.csv').stdout
    baseline = {int(row.split(',')[0]):int(row.split(',')[-1]) for row in before.splitlines()}
    after = {int(r[0]):int(r[-1]) for r in receipt['hardware']}
    assert receipt['model_stopped'] and receipt['four_idle'] and receipt['allocation']==b.JOB
    assert f"{receipt['allocation']}.{receipt['step']}"==b.SERVICE_STEP
    assert set(after)==set(baseline) and len(after)==4 and after==baseline
    current = b.remote(f'squeue -h -j {b.JOB} -o "%i %T %N %e"').stdout.strip()
    assert current.startswith(f'{b.JOB} RUNNING '),current
    # The server's exit handler checks that there are no GPU compute processes.
    write(ROOT/'GPU_IDLE_AFTER_NARR43.json',dict(receipt, prior_mib=baseline, after_mib=after,
        matches_idle_baseline=True, gpu_compute_processes=0, allocation_live=current,
        service_sacct=b.remote(f'sacct -j {b.SERVICE_STEP} --format=JobID,State,ExitCode -n').stdout.strip()))
    print(f'{b.SERVICE_STEP} stopped. GPU idle readings verified: {list(after.values())} MiB.',flush=True)


if __name__=='__main__':
    main()
