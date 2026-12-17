"""One temporary Judge step inside the reserved allocation. There is no policy worker."""
import sys, time, os, fcntl, subprocess, json, signal
from pathlib import Path
root=Path.cwd()
sys.path.insert(0,str(root/'code'))
import resume as rt
work=root/'staging/master_plan_v1'
local=work/'cw_replay_local'
os.umask(0o077)

os.environ.update(GO2_FAST_PROFILE="master-v1/bench/cw-db",PYTHONDONTWRITEBYTECODE="1")
def interrupt(*a):raise KeyboardInterrupt()
signal.signal(signal.SIGTERM,interrupt)
with rt.LOCK.open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert rt.state().startswith('227951 RUNNING ')
 initial=rt.gpu_memory()
 assert max(initial.values())<=16,initial
 assert not any((local/(a+'.jsonl')).exists() for a in ('D','B0'))
 startup=int(time.time())
 prev=root/'logs/judge.raw'
 if prev.exists():prev.rename(root/'logs'/('judge-before-replay-'+str(startup)+'.raw'))
 proc=None
 try:
  spawn=rt.spawn
  def launch(n,log,script,*a,**kw):
   assert script=="services.sh" and a[0]=="judge"
   return spawn(n,log,str(work/'code/cw_unparsed.sh'),*a,**kw)
  rt.spawn=launch
  rt.start_service("judge",rt.PORT)
  rt.health("http://127.0.0.1:%d/v1/models"%rt.PORT,"judge",1500)
  step=rt.owned_step(rt.LOGS/"judge.STEP")
  assert step and rt.active_step(step)
  print("ready",step,rt.gpu_memory(),flush=True)
  cmd="""set -eu; unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy; export b=/file_storage01/home/weiyu/lanyi; cd "$b/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2"; export w="$(dirname "$PWD")"; source "$w/deliver/ENV/activate.sh" cw; export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; exec "$X" -u staging/master_plan_v1/code/cw_db.py 18613"""
  proc=subprocess.Popen(rt.SRUN+["--gres=none","-c6","bash","-c",cmd])
  while proc.poll() is None:
   try:proc.wait(timeout=20)
   except subprocess.TimeoutExpired:pass
  assert proc.returncode==0,proc.returncode
 finally:
  rt.stop_service("judge")
  if proc is not None and proc.poll() is None:proc.terminate()
  rt.require_idle(initial,"cw-replay-"+str(startup))
  print("cleanup",rt.state(),rt.gpu_memory(),flush=True)
