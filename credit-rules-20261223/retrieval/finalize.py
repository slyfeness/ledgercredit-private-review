from common import *
from check_vectors import reencode,check_fast
from live import Engine
from titles import title_trial
import subprocess
if __name__=='__main__':
 t=time.time()
 print('Encoding ended, start acceptance',t,flush=True)
 files=reencode()
 for _ in range(300):
  if Path('fast/layout.json').exists():break
  time.sleep(1)
 engine=Engine()
 check_fast(engine,files)
 title_trial(engine)
 assert load('cache/filter.json')['docs']==14177212
 save('INFOSEEK.json',load('cache/filter.json'))
 save('eligible.json',load('cache/eligible.json'))
 save('acceptance.json',dict(start=t,seconds=time.time()-t,step=os.environ['SLURM_STEP_ID']))
 print('ACCEPTED, launching standalone service test',flush=True)
 os.execv('/bin/bash',['bash','benchmark.sh'])
