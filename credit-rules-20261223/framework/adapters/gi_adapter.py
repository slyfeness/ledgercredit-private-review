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
    from wire_hook import capture_gi
    capture_gi(batch.non_tensor_batch)
    penalty=official("trainer/ppo/ray_trainer.py","apply_invalid_action_penalty")
    batch,metrics=penalty(batch,cfg.env.invalid_action_penalty_coef)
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

import torch

def env_for(trainer):
    if not hasattr(trainer,"_gi_env"):
        from agent_system.environments.env_manager import SearchEnvironmentManager
        from agent_system.environments.env_package.search import build_search_envs, search_projection
        cf=trainer.config
        e=build_search_envs(seed=cf.env.seed,env_num=cf.data.train_batch_size,
                            group_n=cf.env.rollout.n,is_train=True,env_config=cf.env)
        trainer._gi_env=SearchEnvironmentManager(e,search_projection,cf)
    return trainer._gi_env

def run_env(trainer, prompts):
    out,receipt=collect(trainer.config,trainer.tokenizer,prompts,trainer.actor_rollout_wg,env_for(trainer))
    from go2_measure import jappend
    jappend("gi-shape.jsonl",dict(step=int(trainer.global_steps),**receipt))
    if trainer.global_steps >= trainer.total_training_steps:
        trainer._gi_env.envs.close()
    return out

def generate_fields(raw,ids,prob):
    assert len(raw)==ids.shape[0]==prob.shape[0]
    from verl.workers.rollout.sampled_rollout_audit import read_sampled_logprobs
    rows=[item["output_ids"] for item in raw]
    for i,(item,row) in enumerate(zip(raw,rows)):
        read_sampled_logprobs(item,row)
        if set(row[:-1]) & {248046,248044}:raise ValueError("interior EOS")
        if len(row)>10000:raise ValueError("per-call cap")
    native=torch.nn.utils.rnn.pad_sequence([torch.as_tensor(t,dtype=ids.dtype) for t in rows],
            batch_first=True,padding_value=248044)
    native=torch.nn.functional.pad(native,(0,ids.shape[1]-native.shape[1]),value=248044).to(ids.device)
    lengths=torch.tensor(list(map(len,rows)),device=ids.device)
    mask=torch.arange(ids.shape[-1],device=ids.device)[None,:]<lengths[:,None]
    if not torch.equal(native[mask],ids[mask]):raise ValueError("GO2_NUMERIC_STOP mismatched SGLang IDs")
    return native,lengths,mask

def check(batch,step):
    from go2_measure import masked_stats,jappend
    data=batch.batch
    keep=data["response_mask"].bool()
    val=masked_stats((data["rollout_log_probs"][keep].double()-data["old_log_probs"][keep].double()).abs())
    jappend("delta-pre-update.jsonl",{"step":int(step),**val})
    if not(val["mean"]<=0.03 and val["p95"]<=0.15):
        raise FloatingPointError("GO2_NUMERIC_STOP GiGPO")

@lru_cache(None)
def gi_partition():
    src=Path(os.environ["GO2_ROOT"])/"work/verl-agent/verl/utils/seqlen_balancing.py"
    scope={}
    exec(compile(src.read_text(),str(src),"exec"),scope)
    return scope['get_seqlen_balanced_partitions'],scope['log_seqlen_unbalance']

def balance(trainer,batch,metrics,prefix):
    select,stats=gi_partition()
    lengths=batch.batch["attention_mask"].view(len(batch),-1).sum(-1).tolist()
    dp=trainer.actor_rollout_wg.world_size
    groups=select(lengths,k_partitions=dp,equal_size=True)
    idx=torch.tensor([j for group in groups for j in group])
    batch.reorder(idx)
    metrics.update(stats(seqlen_list=lengths,partitions=groups,prefix=prefix))
    from go2_measure import jappend
    jappend("gi-dp-order.jsonl",dict(step=int(trainer.global_steps),groups=groups))

def log_accumulation(mask,mini,batch_idx,scales):
    import torch.distributed as dist
    from go2_measure import jappend
    n=mask.sum(-1).to('cpu').tolist()
    rows=len(n)
    groups=[n[i:i+16] for i in range(0,rows,16)]
    jappend("gi-accumulation-%d.jsonl"%dist.get_rank(),dict(
        rank=dist.get_rank(),mini_index=int(batch_idx),rows=rows,
        group_sizes=[len(g) for g in groups],group_tokens=[int(sum(g)) for g in groups],
        denominator=len(groups),fixed=mini//16,
        actual_scale=sum(scales[k]*v/(v+1e-8) for k,v in enumerate(n)),
        fixed_scale_count=len(groups)/(mini//16)))
