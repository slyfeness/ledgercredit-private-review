"""Synthetic CPU fixtures. Source functions loaded from pinned, unchanged Python ASTs."""
import contextlib, io, json, os, itertools, random, re, string, uuid
from types import SimpleNamespace as NS
from pathlib import Path
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import torch,numpy as np
from upstream import definitions
import eg_recipe
C='CW-GRPO';G='verl-agent';D='Search-R1-for-DeepRAG'
core='verl/trainer/ppo/core_algos.py'
class Batch(dict):
 @property
 def batch_size(self):return [len(next(iter(self.values())))]
def load():
 scope=dict(globals())
 base=definitions(C,core,['compute_grpo_outcome_advantage','compute_cw_grpo_advantage'],scope)
 base['AdvantageEstimator']=NS(GAE='gae',GAE_ROUND='gae-round',GRPO='grpo',CW_GRPO='cw-grpo')
 base['core_algos']=NS(compute_grpo_outcome_advantage=base['compute_grpo_outcome_advantage'],get_adv_estimator_fn={'cw-grpo':base['compute_cw_grpo_advantage']}.__getitem__)
 definitions(C,'verl/trainer/ppo/ray_trainer.py',['compute_advantage','extract_judge_reward_tensor'],base)
 definitions(C,'verl/workers/rollout/sglang_rollout/utils.py',['get_round_last_token_mask'],base)
 gi=definitions(G,'gigpo/core_gigpo.py',['compute_step_discounted_returns','compute_gigpo_outcome_advantage','episode_norm_reward','build_step_group','are_similar','to_hashable','step_norm_reward'],dict(globals()))
 dr=definitions(D,core,['compute_grpo_outcome_advantage'],dict(globals()))
 definitions(D,'verl/utils/reward_score/qa_em.py',['compute_score_em','em_check','normalize_answer'],dr)
 for package,filename,env in [(C,'verl/utils/reward_score/search_r1_like_qa_em.py',base),(G,'agent_system/environments/env_package/search/third_party/skyrl_gym/envs/search/utils.py',gi)]:
  definitions(package,filename,['normalize_answer','em_check','extract_solution','compute_score']+(['count_answer_tags'] if package==C else []),env)
 return base,gi,dr

def fixture(mode,alg):
 rows=[]
 for i in range(8):
  ok=mode=='success' or mode=='mixed' and i%2==0
  T=2+i%3
  if i==7 and alg=='DeepRAG-RL':T=7
  labels=[[int(ok and i!=0 and (i+j)%2==1),int(ok and i!=0 and j!=2)] for j in range(T-1)]+[[0,0]]
  if ok and i==6:labels[-1]=[1,1]
  states=[chr(0x4e01+10*i+j)*16 for j in range(T)] if mode=='failure' else ['same initial state' if not j else ('abcdefghijklmnopqrs'+str(i%2) if j==1 else chr(65+i)*10+str(j)) for j in range(T)]
  rows.append(dict(rep=i,turns=T,retrieval_count=T-1,correct=ok,format_ok=bool(ok or i%3),reward=float(ok),uv=labels,states=states))
 return rows

def classic(rows,alg,cw,dr):
 T=max(r['turns'] for r in rows)
 mask=torch.zeros(8,2*T-1)
 for i,r in enumerate(rows):
  mask[i,:2*r['turns']:2]=1
  if alg=='DeepRAG-RL':
   ans='right' if r['correct'] else 'wrong'
   s="Let's search "*r['turns']+('<answer short>'+ans+'</answer short>' if r['format_ok'] else 'wrong')
   r['synthetic_solution']=s
   r['synthetic_target']=['right']
   with contextlib.redirect_stdout(io.StringIO()):
    r['reward']=float(dr['compute_score_em'](s,{'target':['right']}))
  else:
   r['judge_tasks']=r['turns'] if r['correct'] and alg=='CW-GRPO' else 0
 rewards=torch.zeros_like(mask)
 for i,r in enumerate(rows):rewards[i,2*r['turns']-2]=r['reward']
 uid=np.array(['q']*8)
 if alg=='DeepRAG-RL':
  adv,_=dr['compute_grpo_outcome_advantage'](rewards,mask,uid)
 else:
  batch=NS(batch=Batch(token_level_rewards=rewards,response_mask=mask,round_last_token_mask=cw['get_round_last_token_mask'](mask)),
      non_tensor_batch=dict(answer_reward=[r['reward'] for r in rows],uid=uid,judge_results=[[dict(retrieval_reward=u,thinking_reward=v) for u,v in r['uv']] for r in rows]))
  adv=cw['compute_advantage'](batch,'cw-grpo' if alg=='CW-GRPO' else 'grpo',gamma=100 if alg=='CW-GRPO' else 1.).batch['advantages']
 assert torch.all(adv[mask==0]==0)
 for i,r in enumerate(rows):r['advantages']=adv[i,mask[i].bool()].tolist()

def gigpo(rows,gi):
 pairs=[(i,t) for i,r in enumerate(rows) for t in range(r['turns'])]
 n=len(pairs)
 uid=np.array(['q']*n); tids=np.array([i for i,t in pairs])
 anchors=np.array([rows[i]['states'][t] for i,t in pairs],dtype=object)
 rewards=[rows[i]['reward'] for i,t in pairs]
 steps=np.array([x if t==rows[i]['turns']-1 else 0. for x,(i,t) in zip(rewards,pairs)])
 batch=NS(batch={'input_ids':torch.zeros(n,1)},non_tensor_batch={'rewards':steps,'traj_uid':tids,'active_masks':np.ones(n)})
 rt=gi['compute_step_discounted_returns'](batch,.95)
 groups=gi['build_step_group'](anchors,uid,True,.9)
 a,_=gi['compute_gigpo_outcome_advantage'](torch.tensor(rewards)[:,None],rt,torch.ones(n,1),anchors,uid,tids,step_advantage_w=1.,mode='mean_std_norm',enable_similarity=True,similarity_thresh=.9)
 for j,(i,t) in enumerate(pairs):
  for key,v in [('advantages',a[j,0].item()),('discounted',rt[j].item()),('anchor_group',list(groups).index(groups[j])),('step_reward',steps[j].item())]:
   rows[i].setdefault(key,[]).append(v)

def evidence(rows):
 masks=torch.zeros(8,13)
 for i,r in enumerate(rows):
  T=r['turns']
  first=[1 if i%3 else None,2 if T>2 and i%2 else None,3 if T>3 and i%4 else None]
  r.update(qid='q',K=3,first=first,malformed=not r['format_ok'],outcome=r['reward'],summary=r['correct'])
  masks[i,:2*T:2]=1
 result=eg_recipe.score(rows)
 batch=NS(batch=Batch(response_mask=masks),non_tensor_batch=dict(eg_annotation=rows,uid=['q']*8))
 a=eg_recipe.apply(batch).batch['advantages']
 assert torch.all(a[masks==0]==0)
 for i,(r,x) in enumerate(zip(rows,result)):
  r.update(x)
  assert torch.allclose(a[i,masks[i].bool()],torch.tensor(x['advantages']))
def run():
 cw,gi,dr=load()
 for alg in ('GRPO','CW-GRPO','GiGPO','DeepRAG-RL','EG-GRPO'):
  for mode in ('success','failure','mixed'):
   rows=fixture(mode,alg)
   if alg in ('GRPO','CW-GRPO','GiGPO'):
    for row in rows:
     val='right' if row['correct'] else 'wrong'
     # Only valid actions, isolating advantage estimation from invalid-action penalties.
     row['format_ok']=True
     row['synthetic_solution']='<answer>'+val+'</answer>'
     row['synthetic_target']=['right']
     with contextlib.redirect_stdout(io.StringIO()):
      got=(gi if alg=='GiGPO' else cw)['compute_score'](row['synthetic_solution'],{'target':['right']})
     assert got==row['reward']
     row['reward']=float(got)
   if alg=='EG-GRPO':evidence(rows)
   elif alg=='GiGPO':gigpo(rows,gi)
   else:classic(rows,alg,cw,dr)
   for r in rows:
    if alg!='CW-GRPO':del r['uv']
    if alg!='GiGPO':del r['states']
    if alg not in ('GiGPO','EG-GRPO'):r['rounds']=['search']*r['retrieval_count']+['answer']
   yield alg+'/'+mode,rows
if __name__=='__main__':
 for name,batch in run():
  path=Path('UNIT_IO')/(name+'.json')
  path.parent.mkdir(parents=True,exist_ok=True)
  path.write_text(json.dumps(dict(method=name.split('/')[0],scenario=name.split('/')[1],trajectories=batch),ensure_ascii=False,allow_nan=False,indent=2)+'\n')
  print(name,len(batch))
