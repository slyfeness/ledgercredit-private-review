"""Four RL entry points. Configuration and offline checks only."""
import argparse, ast, difflib, json, os, re, subprocess
from pathlib import Path
from interface import load as read_config, model_path, safe_path, validate_retrieval, read_rows
from integrate import C,G,scripts,change,edit,place,TOOL,base
from upstream import root,pins
from wiki18 import server_args

METHODS=('GRPO','CW-GRPO','EG-GRPO','GiGPO')

def plan(cfg):
 if set(cfg)!={'model','data','retrieval','eg'} or set(cfg['model'])!={'path','chat_template'}:
  raise ValueError('use a single shared model and template')
 safe_path(cfg['model']['path'])
 return {key:dict(phase='rl',model=cfg['model']['path'],sft=False,resume_mode='disable') for key in METHODS}

def check_entry(method,text,model):
 if not text.startswith('echo CPU_INTEGRATION_ONLY >&2; exit 64'):
  raise ValueError('unguarded training command')
 if text.count('trainer.resume_mode=')!=1 or 'trainer.resume_mode=disable' not in text or 'resume_from_path=' in text:
  raise ValueError('checkpoint override')
 args=re.findall(r'(?m)^\s*actor_rollout_ref\.model\.path=(\S+)',text)
 bases=re.findall(r'(?m)^base_model_path=(\S+)',text)
 if method=='GiGPO':
  valid=args==[str(model)] and not bases
 else:
  valid=args==['$base_model_path'] and bases==[str(model)]
 if not valid or text.count('verl.trainer.main_ppo')!=1 or re.search(r'(?i)main_sft|sft_trainer|lora_adapter_path=',text):
  raise ValueError('unexpected policy source or training stage')

def prepare(cfg,w):
 import pyarrow as pa, pyarrow.parquet as pq
 from prepare_train import convert
 plan(cfg)
 rows=read_rows(cfg['data']['input'])
 results={}
 for name in (C,G):
  data=[convert(name,row,i,cfg['data']['reward_route']) for i,row in enumerate(rows)]
  table=pa.Table.from_pylist(data)
  out=w/'private'/name/'train.parquet'
  out.parent.mkdir(parents=True,exist_ok=True)
  pq.write_table(table,out)
  replay=pq.read_table(out)
  if not replay.equals(table):raise ValueError('parquet round trip failed')
  for i,(obj,src) in enumerate(zip(replay.to_pylist(),rows)):
   if obj['metadata']['id']!=src['id'] or obj['extra_info']['index']!=i or obj['reward_model']['ground_truth']['target']!=src['answers'] or src['question'] not in obj['prompt'][-1]['content']:
    raise ValueError('question, ordering or answer list changed')
  results[name]=dict(rows=len(rows),roundtrip=True,columns=table.column_names)
 return results

def build(cfg,w):
 plan(cfg)
 w=safe_path(w)
 validate_retrieval(cfg['retrieval'])
 model=model_path(cfg,w)
 manifest={'methods':{},'phase':'rl','sft':False,'initial_model':cfg['model']['path']}
 patches=w/'patches'
 patches.mkdir(exist_ok=True)
 for name in (C,G):
  src=root(name)
  dst=w/'integrated'/name
  files=scripts[name]+[{C:'verl/trainer/ppo/ray_trainer.py',G:'agent_system/environments/env_package/search/third_party/skyrl_gym/tools/search.py'}[name]]
  if name==C:files.extend(['verl/trainer/ppo/core_algos.py',TOOL])
  extras={C:{'verl/trainer/ppo/eg_recipe.py':'eg_recipe.py'},G:{}}[name]
  patch=''
  # No Git checkout or writes to the upstream repositories.
  for p in files:
   old=(src/p).read_bytes().decode()
   assert old.encode()==subprocess.check_output(['git','-C',src,'show','HEAD:'+p])
   new=edit(name,p,old,cfg,w,model)
   if p.endswith('.sh'):
    new=change(new,'    algorithm.adv_estimator=', '    trainer.resume_mode=disable \\\n    algorithm.adv_estimator=')
   if p.endswith('.py'):ast.parse(new)
   elif p==TOOL:
    import yaml
    assert yaml.safe_load(new)['tools'][0]['config']['topk']==cfg['retrieval']['top_k']
   else:subprocess.run(['bash','-n'],input=new.encode(),check=True)
   patch+=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/'+p,'b/'+p,n=1))
   target=dst/p
   target.parent.mkdir(parents=True,exist_ok=True)
   place(target,new.encode())
   if p.endswith('grpo.sh') and p==scripts[C][0]:
    recipe=change(new,'algorithm.adv_estimator=grpo','algorithm.adv_estimator=eg-grpo')
    for oldv,newv in [('rollout.n=4','rollout.n=8'),('rollout.max_model_len=10240','rollout.max_model_len=65536'),('trainer.n_gpus_per_node=4','trainer.n_gpus_per_node=${EG_GPUS_PER_NODE:?}'),('trainer.total_training_steps=200','trainer.total_epochs=2 \\\n    trainer.total_training_steps=null \\\n    actor_rollout_ref.rollout.temperature=1.0 \\\n    actor_rollout_ref.rollout.top_p=0.95 \\\n    actor_rollout_ref.rollout.top_k=20 \\\n    +actor_rollout_ref.rollout.presence_penalty=1.1')]:
     recipe=change(recipe,oldv,newv)
    recipe=change(recipe,'searchqa-dense-search-r1-grpo-qwen3-8b','eg-grpo')
    recipe=change(recipe,'trainer.nnodes=1','trainer.nnodes=${EG_NNODES:?}')
    recipe=change(recipe,'actor_rollout_ref.actor.use_kl_loss=True','actor_rollout_ref.actor.use_kl_loss=False \\\n    actor_rollout_ref.actor.policy_loss.loss_mode=eg-grpo \\\n    actor_rollout_ref.actor.loss_agg_mode=seq-mean-token-mean')
    recipe=change(recipe,'set -x','(( EG_NNODES * EG_GPUS_PER_NODE == 16 )) || exit 65\nset -x')
    extra=''.join(difflib.unified_diff(new.splitlines(True),recipe.splitlines(True),'a/'+p,'b/'+p,n=1))
    (patches/'EG-GRPO.patch').write_text(extra)
    place(dst/'eg_recipe.sh',recipe.encode())
    subprocess.run(['git','-C',dst,'apply','--check','--unidiff-zero','-'],input=extra.encode(),check=True)
    subprocess.run(['bash','-n',dst/'eg_recipe.sh'],check=True)
  for p,f in extras.items():
   place(dst/p,(base/f).read_bytes())
  # Link unmodified files from the pinned sparse source.
  for p in src.rglob('*'):
   rel=p.relative_to(src)
   if any(x in {'data','tests','test','eval','evaluation','datasets','dev'} for x in rel.parts) or any(x in str(rel).lower() for x in ('reference','review','adjudication','rulings','errata')):continue
   if '.git' in rel.parts or p.is_dir() or p.is_symlink() or str(rel) in files:continue
   a=dst/rel
   if not a.exists():
    a.parent.mkdir(parents=True,exist_ok=True)
    a.symlink_to(p)
  for p in files:
   assert not (dst/p).is_symlink()
   assert (src/p).read_bytes()==subprocess.check_output(['git','-C',src,'show','HEAD:'+p])
  subprocess.run(['git','-C',src,'apply','--check','--unidiff-zero','-'],input=patch.encode(),check=True)
  (patches/(name+'.patch')).write_bytes(patch.encode())
  manifest[name]=dict(commit=pins[name],scripts=scripts[name],changes=files,copy=extras,patch_verified=True)
 retriever='examples/sglang_multiturn/search_r1_like/local_dense_retriever/retrieval_server.py'
 manifest['retriever']=[str(w/'integrated'/C/retriever),*server_args(cfg)]
 manifest['EG-GRPO']=dict(script='eg_recipe.sh',prerequisite='approved evidence and outcome annotations')
 for key,name,path in [('GRPO',C,scripts[C][0]),('CW-GRPO',C,scripts[C][1]),('GiGPO',G,scripts[G][0]),('EG-GRPO',C,'eg_recipe.sh')]:
  dst=w/'integrated'/name
  info=dict(script=str(dst/path),model=str(model),chat_template=cfg['model']['chat_template'],train=str(w/'private'/name/'train.parquet'),retrieval=cfg['retrieval'],training=False,phase="rl",sft=False,resume_mode="disable")
  if name==C:info['tool']=str(dst/TOOL)
  if key=='EG-GRPO':info['claims_file']=cfg['eg']['claims_file']
  check_entry(key,Path(info['script']).read_text(),model)
  manifest['methods'][key]=info
 if set(manifest['methods'])!=set(METHODS):raise RuntimeError('unexpected method set')
 return manifest


def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--config',required=True)
 parser.add_argument('--method',choices=METHODS)
 parser.add_argument('--convert',action='store_true')
 args=parser.parse_args()
 cfg=read_config(args.config)
 work=safe_path(os.environ['w'])
 if args.convert:
  if args.method:parser.error('--convert prepares both formats at once')
  result=prepare(cfg,work)
 else:
  result=build(cfg,work)
  if args.method:result=result['methods'][args.method]
 print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
