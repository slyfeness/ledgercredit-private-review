import fcntl,os,sys,time,json,subprocess
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'code'))
import resume as rt
work=root/'staging/master_plan_v1/GI_PROMPT_DIAG'
dest=work/sys.argv[1]
assert dest.name in ('replay1','replay2','replay3','replay4')
os.umask(0o077)
os.environ.update(GO2_PAGED_RETRIEVAL='1',GO2_PARSE='native',GO2_FAST_PROFILE='master-v1/bench/gi-effect',
 GO2_FAST_FINAL='1',GO2_REMOVE_PADDING='1',GO2_RMPAD_NOW='1',GO2_FAST_OFFLOAD='baseline',GO2_NO_OFFLOAD='0',
 GO2_FAST_MTP='0',GO2_DYNAMIC_BATCH='0',GO2_FAST_TP='',GO2_FAST_GRAPH='0',GO2_FAST_EXPORT='',
 GO2_FAST_EXPORT_ONLY='0',GO2_RETRIEVAL_DEVICE='gpu',GO2_GI_MEM_TRACE='0',GO2_LOGIT_CHUNK_OVERRIDE='4096',GO2_FAST_MEM='0.3')
with rt.LOCK.open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert rt.state().startswith('227951 RUNNING ')
 initial=rt.gpu_memory();assert max(initial.values())<=16
 dest.mkdir()
 started=int(time.time())
 log=root/'logs/retrieve.raw'
 if log.is_file():log.rename(root/'logs'/('retrieve-before-gi-diag-'+str(started)+'.raw'))
 proc=None
 try:
  rt.start_service('retrieve','gpu')
  rt.health('http://127.0.0.1:8000/openapi.json','retrieve',480)
  rt.cpu(rt.BASE/'envs/retrieval_e5_20261211/bin/python',root/'code/retrieval_paging_smoke.py',dest/'PAGING.json')
  rt.stamp('GI_CAPTURE_START '+dest.name)
  with (dest/'train.raw').open('w') as out:
   proc=subprocess.Popen(rt.SRUN+['--gres=gpu:4','-c18','bash',str(work/'diagnostic.sh'),str(dest),'cw','GiGPO','4B','2','3','four'],stdout=out,stderr=subprocess.STDOUT)
   while proc.poll() is None:
    try:proc.wait(timeout=30)
    except subprocess.TimeoutExpired:pass
  ok=(dest/'DIAG_DONE').is_file() and 'GI_CAPTURE_ONLY_DONE' in (dest/'train.raw').read_text(errors='replace')
  assert not (dest/'metrics.jsonl').exists()
  print('Captured',ok,rt.owned_step(dest/'STEP'),flush=True)
  assert ok
 finally:
  if proc and proc.poll() is None:rt.kill(proc,dest/'STEP')
  rt.stop_service('retrieve')
  rt.require_idle(initial,'gi-context-'+str(started))
  print('cleanup',rt.state(),rt.gpu_memory(),flush=True)
