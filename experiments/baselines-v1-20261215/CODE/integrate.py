"""Materialize an isolated source overlay and check patches. Never execute the launchers."""
from upstream import root,pins
from pathlib import Path
import ast,difflib,os,subprocess,hashlib,json
from wiki18 import server_args
C='CW-GRPO'; G='verl-agent'; D='Search-R1-for-DeepRAG'
cw='examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_'
scripts={C:[cw+'grpo.sh',cw+'cw-grpo.sh'],G:['examples/gigpo_trainer/run_search.sh'],D:['scripts/nq_hotpotqa/v0.2/train_deeprag_grpo.sh']}
w=Path(os.environ['w'])
base=Path(__file__).resolve().parent
from interface import load,model_path,safe_path,validate_retrieval
TOOL='examples/sglang_multiturn/config/tool_config/search_tool_config.yaml'
def change(src,old,new):
 if src.count(old)!=1:raise ValueError(old)
 return src.replace(old,new)
def edit(name,path,s,cfg,w,model):
 r=validate_retrieval(cfg['retrieval'])
 if path==TOOL:
  return change(s,'retrieval_service_url: http://127.0.0.1:8000/retrieve','retrieval_service_url: '+json.dumps(r['url'])+'\n      topk: '+str(r['top_k']))
 data=str(w/'private'/name/'train.parquet')
 if path.endswith('.sh'):
  # No eval data are authorized. A missing validation path must block launch.
  val='$'+'{AUTHORIZED_VALIDATION_FILE:?no validation data authorized}'
  if name==C:
   s=change(s,'PROJECT_DIR=/path/to/project','PROJECT_DIR='+str(w/'integrated'/name))
   s=change(s,'/path/to/qwen3-8b',str(model))
   s=change(s,'$PROJECT_DIR/data/search-r1/train.parquet',data)
   s=change(s,'$PROJECT_DIR/data/search-r1/filtered_test.parquet',val)
  if name==G:
   s=change(s,"env.search.search_url='http://127.0.0.1:8000/retrieve'", "env.search.search_url='"+r['url']+"' \\\n    env.search.topk="+str(r['top_k']))
   s=change(s,'Qwen/Qwen2.5-7B-Instruct',str(model))
   s=change(s,'$HOME/data/searchR1_processed_direct/train.parquet',data)
   s=change(s,'$HOME/data/searchR1_processed_direct/test.parquet',val)
  if name==D:
   s=change(s,'retriever.url="http://127.0.0.1:8000/retrieve"','retriever.url="'+r['url']+'"')
   s=change(s,'retriever.topk=3','retriever.topk='+str(r['top_k']))
   s=change(s,'xinyanguan/deeprag_checkpoint/llama-sft/hotpot-wikihop-full',str(model))
   s=change(s,'xinyanguan/Search-R1/data/deeprag/train.parquet',data)
   s=change(s,'xinyanguan/Search-R1/data/hotpot-dev-1k/train.parquet',val)
   s=change(s,'export ES_HOST=30.246.242.73','# wiki18 uses local HTTP')
  return 'echo CPU_INTEGRATION_ONLY >&2; exit 64\n'+s
 if path.endswith('core_algos.py'):
  token='@register_policy_loss("vanilla")'
  return change(s,token,'from verl.trainer.ppo.eg_recipe import policy_loss as eg_loss\nregister_policy_loss("eg-grpo")(eg_loss)\n\n'+token)
 if name==D:
  return change(s,"self.retriever = BM25(tokenizer=self.tokenizer, index_name='wiki')","from search_r1.llm_agent.wiki18 import Wiki18\n        self.retriever = Wiki18(config.search_url)")
 if name==G:
  return change(s,'"query": query, "topk": topk, "return_scores": return_scores','"queries": [query], "topk": topk, "return_scores": return_scores')
 if path.endswith('ray_trainer.py'):
  s=change(s,'    elif adv_estimator == AdvantageEstimator.CW_GRPO:', '    elif adv_estimator == "eg-grpo":\n        from verl.trainer.ppo.eg_recipe import apply\n        return apply(data)\n    elif adv_estimator == AdvantageEstimator.CW_GRPO:')
  return change(s,'                        if self.config.reward_model.launch_reward_fn_async:\n                            future_reward =', '''                        if self.config.algorithm.adv_estimator == "eg-grpo":
                            if self.config.reward_model.launch_reward_fn_async:
                                raise ValueError("EG requires precomputed evidence attribution")
                            from verl.trainer.ppo.eg_recipe import reward
                            reward_tensor, reward_extra_infos_dict = reward(batch)
                        elif self.config.reward_model.launch_reward_fn_async:
                            future_reward =''')
 raise ValueError(path)

def place(path,content):
 # Never write through a link to a pinned source on subsequent overlay builds.
 import tempfile
 with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
  f.write(content)
 os.replace(f.name,path)
def build(cfg,w):
 w=safe_path(w)
 validate_retrieval(cfg['retrieval'])
 model=model_path(cfg,w)
 manifest={'methods':{}}
 patches=w/'patches'
 patches.mkdir(exist_ok=True)
 for name in scripts:
  src=root(name)
  dst=w/'integrated'/name
  files=scripts[name]+[{C:'verl/trainer/ppo/ray_trainer.py',G:'agent_system/environments/env_package/search/third_party/skyrl_gym/tools/search.py',D:'search_r1/llm_agent/generation.py'}[name]]
  if name==C:files.extend(['verl/trainer/ppo/core_algos.py',TOOL])
  extras={C:{'verl/trainer/ppo/eg_recipe.py':'eg_recipe.py'},G:{},D:{'search_r1/llm_agent/wiki18.py':'wiki18.py'}}[name]
  patch=''
  # No Git checkout or writes to the upstream repositories.
  for p in files:
   old=(src/p).read_bytes().decode()
   assert old.encode()==subprocess.check_output(['git','-C',src,'show','HEAD:'+p])
   new=edit(name,p,old,cfg,w,model)
   if p.endswith('.py'):ast.parse(new)
   elif p==TOOL:
    import yaml
    assert yaml.safe_load(new)['tools'][0]['config']['topk']==cfg['retrieval']['top_k']
   else:subprocess.run(['bash','-n'],input=new.encode(),check=True)
   patch+=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/'+p,'b/'+p,n=0 if name==D else 1))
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
    (base.parent/'PATCHES/EG-GRPO.patch').write_text(extra)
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
 for key,name,path in [('GRPO',C,scripts[C][0]),('CW-GRPO',C,scripts[C][1]),('GiGPO',G,scripts[G][0]),('DeepRAG-RL',D,scripts[D][0]),('EG-GRPO',C,'eg_recipe.sh')]:
  dst=w/'integrated'/name
  info=dict(script=str(dst/path),model=str(model),chat_template=cfg['model']['chat_template'],train=str(w/'private'/name/'train.parquet'),retrieval=cfg['retrieval'],training=False)
  if name==C:info['tool']=str(dst/TOOL)
  if key=='EG-GRPO':info['claims_file']=cfg['eg']['claims_file']
  manifest['methods'][key]=info
 return manifest

def stage():
 manifest=build(load('CONFIG.example.json'),w)
 for p in (w/'patches').glob('*.patch'):
  place(base.parent/'PATCHES'/p.name,p.read_bytes())
 (base.parent/'CHECKS/overlay.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':stage()
