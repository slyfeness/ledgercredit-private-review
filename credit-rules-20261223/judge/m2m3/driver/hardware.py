from pathlib import Path as P
import time,subprocess,json,os
while True:
 d=subprocess.run(['nvidia-smi','--id='+os.environ['CUDA_VISIBLE_DEVICES'],'--query-gpu=index,memory.used,utilization.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True)
 with open('COST/hardware.jsonl','a') as f:print(json.dumps(dict(t=time.time(),readings=d.stdout,rc=d.returncode)),file=f)
 time.sleep(5)
