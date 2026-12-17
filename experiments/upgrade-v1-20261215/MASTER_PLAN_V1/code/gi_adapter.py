"""Use GiGPO's own environments, 1-row-per-action collector and estimator in the CW process."""
from pathlib import Path
import ast,copy,os,torch,numpy as np,json
from functools import lru_cache
from verl import DataProto

@lru_cache(None)
def official(rel, fn):
    # Same Python operator, without importing a second 'verl' into sys.modules.
    path=Path(os.environ["GO2_ROOT"])/"work/verl-agent/verl"/rel
    f=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==fn)
    ns=dict(torch=torch,np=np,DataProto=DataProto)
    exec(compile(ast.Module([f],type_ignores=[]),str(path),'exec'),ns)
    return ns[fn]

def collect(cfg,tokenizer,gen,worker,env):
    from agent_system.multi_turn_rollout.rollout_loop import TrajectoryCollector
    from agent_system.multi_turn_rollout.utils import adjust_batch
    from gigpo import core_gigpo
    from omegaconf import open_dict
    dataset=TrajectoryCollector(cfg,tokenizer,processor=None)
    data=dataset.multi_turn_loop(gen_batch=gen, actor_rollout_wg=worker, envs=env, is_train=True)
    data.batch["step_rewards"]=core_gigpo.compute_step_discounted_returns(batch=data,gamma=cfg.algorithm.gamma)
    assert "multi_modal_inputs" not in data.non_tensor_batch
    fields=cfg.actor_rollout_ref
    assert (fields.actor.ppo_micro_batch_size_per_gpu,
            fields.ref.log_prob_micro_batch_size_per_gpu,
            fields.rollout.log_prob_micro_batch_size_per_gpu)==(1,1,1)
    result=adjust_batch(cfg,data,mode="copy")
    return result,record_shape(len(data),len(result),cfg.trainer.n_gpus_per_node*cfg.trainer.nnodes)

def record_shape(n,padded,dp):
    assert dp==4 and padded==((n+dp-1)//dp)*dp and n>0
    rows=padded//dp
    mini=512//dp
    upstream=((n+dp*32-1)//(dp*32))*(dp*32)
    groups=[(min(rows-i,mini)+15)//16 for i in range(0,rows,mini)]
    return dict(real=n,padded=padded,added=padded-n,share=(padded-n)/padded,
       per_rank=rows,virtual_micro=16,group_counts=groups,scale_by_mini=[1.0]*len(groups),
       fixed_divisor_scale_same_rows=[g/(mini//16) for g in groups],
       upstream_rows=upstream,upstream_added=upstream-n,upstream_share=(upstream-n)/upstream,
       upstream_scale=[((min(upstream//dp-i,mini)+15)//16)/(mini//16) for i in range(0,upstream//dp,mini)])

def episode_scores(batch,tokenizer):
    from agent_system.reward_manager.episode import EpisodeRewardManager
    return EpisodeRewardManager(tokenizer,num_examine=0)(batch)

def estimate(batch,cfg):
    from gigpo import core_gigpo
    penalty=official("trainer/ppo/ray_trainer.py","apply_invalid_action_penalty")
    batch,metrics=penalty(batch,cfg.actor_rollout_ref.actor.invalid_action_penalty_coef)
    t,m=batch.batch,batch.non_tensor_batch
    t["token_level_rewards"]=t["token_level_scores"]
    g=cfg.algorithm.gigpo
    t["advantages"],t["returns"]=core_gigpo.compute_gigpo_outcome_advantage(
        token_level_rewards=t["token_level_rewards"],step_rewards=t["step_rewards"],
        response_mask=t["response_mask"],anchor_obs=m["anchor_obs"],index=m["uid"],
        traj_index=m["traj_uid"],step_advantage_w=g.step_advantage_w,mode=g.mode,
        enable_similarity=g.enable_similarity,similarity_thresh=g.similarity_thresh)
    return batch,metrics

def weights(mask, mini, fixed=False):
    # Keep the normalization in the upstream code for each virtual group, including the tail.
    assert mini%16==0
    n=mask.sum(dim=-1).double()
    denom=mini//16 if fixed else (len(n)+15)//16
    w=torch.cat([(v+1e-8)/(v.sum()+1e-8)/denom for v in n.split(16)])
    return w.tolist()
