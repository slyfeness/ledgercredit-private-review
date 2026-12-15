import sys,os,importlib,traceback,time,json
from pathlib import Path
side=sys.argv[1]
dest=Path(os.environ['d'])/'ENV'
root=Path(os.environ['w'])/'work'/('CW-GRPO' if side=='cw' else 'verl-agent')
sys.path.insert(0,str(root))
import torch,transformers
print("torch",torch.__version__,"transformers",transformers.__version__,flush=True)
targets=['verl.trainer.main_ppo','verl.workers.fsdp_workers']
if side=='cw':
 targets+=['sglang.srt.function_call.function_call_parser','verl.workers.rollout.sglang_rollout.sglang_rollout']
else:
 targets+=['verl.workers.rollout.vllm_rollout.vllm_rollout_spmd','verl.workers.sharding_manager.fsdp_vllm']
verified=[]
for name in targets:
 print('IMPORT',name,flush=True)
 try:
  mod=importlib.import_module(name)
  if name.endswith('main_ppo'):
   assert callable(mod.main) and callable(mod.run_ppo)
   assert Path(mod.__file__).absolute()==root/'verl/trainer/main_ppo.py'
   (dest/(side+'-entry.json')).write_text(json.dumps(dict(job=os.environ['SLURM_JOB_ID'],module=name,source=mod.__file__,entry=['main','run_ppo'],cpu=True),indent=2)+'\n')
  print('OK',name,flush=True)
  verified.append(name)
 except Exception:
  traceback.print_exc()
  if name=='verl.trainer.main_ppo':sys.exit(1)
assert not torch.cuda.is_initialized()
(dest/(side+'-imports.json')).write_text(json.dumps(dict(job=os.environ['SLURM_JOB_ID'],targets=targets,imported=verified),indent=2)+'\n')
assert targets==verified
