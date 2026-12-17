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
