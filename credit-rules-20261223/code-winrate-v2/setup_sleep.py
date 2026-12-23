import sys,time,os,subprocess
from judges import switch,api
for name,pid in zip(['judge27a','judge27b'],sys.argv[1:]):
 for n in range(420):
  os.kill(int(pid),0)
  try:
   api(name);break
  except Exception:time.sleep(2)
 else:raise RuntimeError(name)
 print(name,'ready')
 def memory():
  print(subprocess.check_output(['nvidia-smi','--id='+os.environ['CUDA_VISIBLE_DEVICES'],'--query-gpu=index,memory.used','--format=csv,noheader'],text=True))
 memory();switch(name,'sleep');memory()
print('JUDGES ASLEEP')
