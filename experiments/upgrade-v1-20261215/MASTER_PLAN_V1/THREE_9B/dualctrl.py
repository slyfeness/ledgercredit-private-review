"""Manage only a temporary local TP2 Judge. No trainer or generation workloads."""
import os,sys,subprocess,time,fcntl,signal
from pathlib import Path
sys.path.insert(0,'code')
import resume as rt

y=Path('staging/master_plan_v1/THREE_9B')
os.umask(0o077)
os.environ.update(GO2_FAST_PROFILE='master-v1/bench/temp-replay',PYTHONDONTWRITEBYTECODE="1")
def interrupt(*args):raise KeyboardInterrupt()
signal.signal(signal.SIGTERM,interrupt)
with rt.LOCK.open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert rt.state().startswith('227951 RUNNING ')
    initial=rt.gpu_memory()
    assert max(initial.values())<=16,initial
    assert (y/'private/t1-cycle-cw9-2.jsonl').is_file()
    assert not (y/'private/dual-t1.jsonl').exists()
    src=Path("code/services.sh").read_text()
    assert src.count('${cards[2]},${cards[3]}')==1
    src=src.replace('${cards[2]},${cards[3]}','${cards[0]},${cards[1]}').replace('logs/$mode.STEP','logs/sibling.STEP')
    src=src.replace('localdir=/tmp/go2-judge.pgiVwyJb','localdir=$(mktemp -d /tmp/go2-judge.XXXXXXXX)')
    assert 'logs/sibling.STEP' in src
    path=(y/'private'/'second.sh').absolute()
    path.write_text(src)
    assert 'CUDA_VISIBLE_DEVICES="${cards[0]},${cards[1]}"' in src
    marker=rt.LOGS/'sibling.STEP'
    assert not marker.exists() or not rt.active_step(rt.owned_step(marker))
    marker.unlink(missing_ok=True)
    assert int(rt.PORT)==18613
    stamp=str(int(time.time()))
    f=Path('logs/judge.raw')
    if f.exists():f.rename(f.parent/f'single-t1-{stamp}.raw')
    proc=None
    try:
        rt.start_service('judge',rt.PORT)
        rt.SERVICES["sibling"]=(rt.spawn(4,rt.LOGS/'sibling.raw',path,'judge',18614),marker)
        rt.health('http://127.0.0.1:18614/v1/models','sibling',1500)
        print('sibling',rt.owned_step(marker),flush=True)
        rt.health('http://127.0.0.1:18613/v1/models','judge',1500)
        print(rt.owned_step(rt.LOGS/'judge.STEP'),rt.gpu_memory(),flush=True)
        env=dict(os.environ,b=str(rt.BASE))
        shell='set -eu; unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy; w="$(dirname "$PWD")"; source "$w/deliver/ENV/activate.sh" cw; export OMP_NUM_THREADS=2 MKL_NUM_THREADS=1; exec "$X" -u staging/master_plan_v1/THREE_9B/dualbench.py'
        proc=subprocess.Popen(rt.SRUN+['--gres=none','-c6','bash','-c',shell],env=env)
        while True:
            try:rc=proc.wait(timeout=30);break
            except subprocess.TimeoutExpired:continue
        assert rc==0,rc
    finally:
        rt.stop_service('sibling')
        rt.stop_service('judge')
        if proc and proc.poll() is None:proc.terminate()
        rt.require_idle(initial,'dual-replay-'+stamp)
        rt.stamp("CYCLE_EXIT "+stamp)
        print('cleanup',rt.state(),rt.gpu_memory(),flush=True)
