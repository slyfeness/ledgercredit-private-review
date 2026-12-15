"""No data, model weights, cluster launchers, or training loops are executed on this path."""
import subprocess,sys,os,json,importlib.metadata as im
from pathlib import Path
base=Path(os.environ['base'])
def check(name,wd,parts):
    env={**os.environ,'PYTHONPATH':str(wd)+os.pathsep+os.environ['PYTHONPATH']}
    proc=subprocess.run([sys.executable,'-B','-c',parts],env=env,cwd=wd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=150)
    (Path('LOGS')/(name+'.log')).write_bytes(('Import probe only\n'+parts+'\n').encode()+proc.stdout+f'\nexit={proc.returncode}\n'.encode())
    return proc.returncode
assert os.environ['CUDA_VISIBLE_DEVICES']==''
results={'cpu_job':os.environ['SLURM_JOB_ID'],'versions':{},'entry_imports':{},'components':{}}
for dep in ('ray','sglang','vllm','torch','hydra-core','transformers','tensordict','omegaconf','beir','pyarrow'):
    try: results['versions'][dep]=im.version(dep)
    except im.PackageNotFoundError:results['versions'][dep]=None
for name,src in [('GRPO','CW-GRPO'),('CW-GRPO','CW-GRPO'),('GiGPO','verl-agent'),('DeepRAG-RL','Search-R1-for-DeepRAG'),('EG-GRPO','CW-GRPO')]:
    root=base/'integrated'/src
    assert (root/'verl/trainer/main_ppo.py').is_file()
    results['entry_imports'][name]=check(name,root,'import verl.trainer.main_ppo')
results['entry_imports']['LedgerCredit']=check('LedgerCredit',Path(os.environ['k']),'from ledger_grpo.framework import core,semantic,training;import importlib;importlib.import_module("ledger_grpo.framework."+"_".join(("hf","backend")))')
for dep in ['sglang','ray','hydra','tensordict','omegaconf','beir']:
    results['components'][dep]=check('import_'+dep,Path.cwd(),'import '+dep)
results['cpu_config_only']=check('model_config',Path.cwd(),"from transformers import AutoConfig,AutoTokenizer;model="+repr(json.loads((base/'deliver/CHECKS/compat.json').read_text())['model'])+";print(AutoConfig.from_pretrained(model,local_files_only=True).model_type,type(AutoTokenizer.from_pretrained(model,local_files_only=True)).__name__)")
print(json.dumps(results,indent=2))
Path('LOGS/preflight.json').write_text(json.dumps(results,indent=2)+'\n')
