import os,subprocess as sp,shutil,pathlib,re
from pathlib import Path
w=Path(os.environ['w'])
a=Path(os.environ['a'])
for id,name,pin,roots in [('c','CW-GRPO','7c149aefbec844f5a374f6d0b3a0e09ac6b92994',['verl']),('g','verl-agent','20bd331bdbc9026a5668e11362178e10ab7400c8',['verl','agent_system','gigpo'])]:
 s=Path(os.environ[id])
 assert sp.check_output(['git','-C',s,'rev-parse','HEAD']).decode().strip()==pin
 dst=w/'work'/name
 dst.mkdir(exist_ok=True)
 names=sp.check_output(['git','-C',s,'ls-files','-z','--',*roots]).decode().strip('\0').split('\0')
 for f in names:
  if re.search(r'(^|/)(tests?|datasets|data|evaluation|eval|dev)/|adjudication|rulings|errata|reference|review',f,re.I):continue
  p=s/f
  if not p.is_file() or p.is_symlink():continue
  t=dst/f
  t.parent.mkdir(parents=True,exist_ok=True)
  if not t.exists():t.symlink_to(p)
 if id=='c':
  for fn in ['verl/trainer/ppo/core_algos.py','verl/trainer/ppo/ray_trainer.py','verl/trainer/ppo/eg_recipe.py']:
   orig=a.parent/'integrated'/name/fn
   t=dst/fn
   if t.is_symlink():t.unlink()
   if not t.exists():shutil.copyfile(orig,t)
 print(name,pin,len(names),flush=True)
