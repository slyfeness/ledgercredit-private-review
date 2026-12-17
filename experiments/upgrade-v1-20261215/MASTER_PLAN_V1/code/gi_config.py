"""Hydra bridge. Retain the GiGPO rollout loop and original data. One actor row for each action."""
from pathlib import Path
def modify(opts,root,partition,work):
    orig=dict(line.split("=",1) for line in (work/"think10k-cpu/evidence/CONFIG/GiGPO.argv").read_text().splitlines() if line)
    gi=partition/"train-verl-agent.parquet"
    assert gi.exists()
    for k,v in orig.items():
        if k.startswith(("algorithm.gigpo.","env.","actor_rollout_ref.actor.invalid_action_penalty_coef","actor_rollout_ref.actor.use_invalid_action_penalty")):
            opts["++"+(k.replace("actor_rollout_ref.actor.","env."))]=v
        elif k in ("algorithm.adv_estimator","algorithm.gamma","actor_rollout_ref.actor.optim.lr_warmup_steps_ratio",
            "actor_rollout_ref.actor.optim.lr","actor_rollout_ref.actor.ppo_mini_batch_size",
            "actor_rollout_ref.actor.kl_loss_coef","actor_rollout_ref.actor.kl_loss_type","actor_rollout_ref.actor.entropy_coeff",
            "data.max_response_length"):
            opts[k]=v
    opts["data.train_files"]=str(gi)
    opts["data.val_files"]=str(gi)
    opts.update({"data.max_prompt_length":"55536","data.truncation":"error",
        "actor_rollout_ref.rollout.n":"1","actor_rollout_ref.rollout.multi_turn.enable":"false",
        "actor_rollout_ref.rollout.multi_turn.max_assistant_new_tokens":"null",
        "actor_rollout_ref.rollout.calculate_log_probs":"true",
        "actor_rollout_ref.rollout.multi_turn.tool_config_path":"null",
        "actor_rollout_ref.rollout.temperature":"1.0","actor_rollout_ref.rollout.top_p":"1.0","actor_rollout_ref.rollout.top_k":"-1",
        "++env.rollout.n":"8","++env.search.search_url":"http://127.0.0.1:8000/retrieve",
        "++env.search.log_requests":"false","++env.search.timeout":"60",
        "++env.resources_per_worker.num_gpus":"0","++env.resources_per_worker.num_cpus":"0.1",
        "++algorithm.filter_groups.enable":"false","++algorithm.filter_groups.max_num_gen_batches":"10",
        "++algorithm.rollout_correction":"null","++algorithm.rollout_mode":"gigpo_env"})
    assert "++env.env_name" in opts and opts["++env.env_name"]=="search"
