"""End the selected model step and audit GPU release while retaining its allocation."""
import json
import shlex
from time import sleep

import service_backend as b
from run_narr3 import idle_samples


def main():
    assert (b.ROOT / 'IDLE_PREFLIGHT.json').exists(), 'This run did not acquire an idle service'
    if b.SERVICE_STEP in b.active_steps():
        with b.Relay('speed-mtp/runtime') as relay:
            b.write(b.ROOT / 'IDLE_BEFORE_STOP.json', idle_samples(relay))
        b.remote(f'scancel --signal=TERM {b.SERVICE_STEP}')
        for _ in range(40):
            if b.SERVICE_STEP not in b.active_steps():
                break
            sleep(3)
        else:
            raise RuntimeError(f'Service step {b.SERVICE_STEP} did not exit')

    audit = r'''set -eu
devices="$CUDA_VISIBLE_DEVICES"
for attempt in 1 2 3 4 5; do
    rows=$(nvidia-smi --id="$devices" --query-gpu=index,name,memory.total,memory.used --format=csv,noheader,nounits)
    apps=$(nvidia-smi --id="$devices" --query-compute-apps=pid --format=csv,noheader,nounits)
    test -z "$apps"
    if printf '%s\n' "$rows" | awk -F, '($4+0)!=0{exit 1}'; then break; fi
    if test "$attempt" != 5; then sleep 4; fi
done
printf '%s\n' "$rows"
'''
    cmd = (f'srun --jobid={b.JOB} --overlap --exact --gres=gpu:4 -N1 -n1 -c1 '
           f'bash {shlex.quote(b.WRAPPER)} bash -c {shlex.quote(audit)}')
    probe = b.remote(cmd, timeout=55)
    cards = [line.split(',') for line in probe.stdout.splitlines() if len(line.split(',')) == 4]
    assert len(cards) == 4 and {int(row[0]) for row in cards} == {3, 4, 5, 6}
    current = b.remote(f'squeue -h -j {b.JOB} -o "%i %T %N %e"').stdout.strip()
    assert current.startswith(f'{b.JOB} RUNNING '), current
    path = b.ROOT / 'GPU_IDLE_AFTER_NARR3.json'
    before = b.remote(f'cat {shlex.quote(b.LOCATION + "/runtime/GPU_BEFORE.csv")}').stdout
    previous_idle = {int(row.split(',')[0]): int(row.split(',')[-1]) for row in before.splitlines()}
    details = dict(allocation=b.JOB, service_step=b.SERVICE_STEP, model_stopped=b.SERVICE_STEP not in b.active_steps(),
                   allocation_live=current, gpu_compute_processes=0, workload_lock_acquired_for_probe=True,
                   cards=[dict(index=int(row[0]), model=row[1].strip(), total_mib=int(row[2]), used_mib=int(row[3])) for row in cards],
                   four_zero_mib=all(int(r[3]) == 0 for r in cards),
                   previous_idle_mib=previous_idle,
                   matches_previous_idle=all(int(r[3]) == previous_idle[int(r[0])] for r in cards),
                   service_sacct=b.remote(f'sacct -j {b.SERVICE_STEP} --format=JobID,State,ExitCode -n').stdout.strip())
    b.write(path, details)
    print(json.dumps(details), flush=True)


if __name__ == '__main__':
    main()
