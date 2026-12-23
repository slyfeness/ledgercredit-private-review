"""Resolve the exact training overrides for a single authorized GPU_GO2 attempt."""
import json
import os
import sys
from pathlib import Path

from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf

root=Path(os.environ["GO2_ROOT"])
dest=Path(os.environ["GO2_CASE"])
work=Path(os.environ["w"])
base=Path(os.environ["b"])
mode, size, retry, memory_stage, worker_count = sys.argv[1:]
fast_final = os.environ.get("GO2_FAST_FINAL") == "1"
wire=mode!="speed" and not fast_final
gi=os.environ["GO2_ENGINE"]=="gi"
name=mode if mode!="speed" else ("GiGPO" if gi else "GRPO")
repo="verl-agent" if gi else "CW-GRPO"
model=next((base/"models").glob("Qwen3.5-4B--*")) if size=="4B" else base/"models/Qwen3.5-9B"
partition=work/("wiring227951" if wire else "speed227951")
data=Path(__file__).parent/"train.parquet"
assert (model/"config.json").is_file() and data.is_file()
saved=work/"think10k-cpu/evidence/CONFIG"/("GRPO.argv" if mode=="GiGPO" else f"{name}.argv")
opts=dict(line.split("=",1) for line in saved.read_text().splitlines() if line)
updates={
    "data.train_files":str(data), "data.val_files":str(data), "actor_rollout_ref.model.path":str(model),
    "data.train_batch_size":"8" if wire else "16",
    "trainer.n_gpus_per_node":worker_count, "trainer.total_training_steps":"1" if wire else "2",
    "trainer.save_freq":"-1","trainer.test_freq":"-1","trainer.logger":"[console]",
    "trainer.default_local_dir":str(dest),"trainer.val_before_train":"false","trainer.rollout_data_dir":"null",
}
if gi:
    updates["env.rollout.n"]="4" if wire else "8"
    # Historical long-context GPU attempts reported OOM in logprob at 32 per GPU.
    updates["actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu"]="4"
    updates["actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu"]="2"
    updates["actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu"]="2"
    updates["actor_rollout_ref.rollout.enforce_eager"]="true"
else:
    updates["actor_rollout_ref.rollout.n"]="4" if wire else "8"
    updates["actor_rollout_ref.rollout.calculate_log_probs"]="false"  # sampling-time audit supplies the independent side
    updates["trainer.validation_data_dir"]="null"
    if size=="9B" and int(memory_stage)>=3:
        # The default 9B TP1 pool advertised fewer than 50k KV slots.
        updates["actor_rollout_ref.rollout.gpu_memory_utilization"]="0.38"
    updates["actor_rollout_ref.rollout.multi_turn.tool_config_path"]=str(root/"code"/("search_tool_wire.yaml" if wire else "search_tool.yaml"))
    if mode in ("CW-GRPO","EG-GRPO"):
        assert os.environ["CW_JUDGE_URL"].startswith("http://127.0.0.1:")
if int(memory_stage)>=1 and gi:
    updates["actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu"]="1"
    updates["actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu"]="1"
    updates["actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu"]="1"
if int(memory_stage)>=2:
    updates["actor_rollout_ref.actor.fsdp_config.param_offload"]="true"
    updates["actor_rollout_ref.actor.fsdp_config.optimizer_offload"]="true"
if int(memory_stage)>=3:
    updates["actor_rollout_ref.model.enable_gradient_checkpointing"]="true"

ray_prefix="ray_init" if gi else "ray_kwargs.ray_init"
updates["+"+ray_prefix+"._temp_dir"]=os.environ["RAY_TMPDIR"]
for key in ("TMPDIR","TMP","TEMP","TRITON_CACHE_DIR","TORCHINDUCTOR_CACHE_DIR","GO2_CASE",
            "GO2_MODE","LEDGER_ROLLOUT_AUDIT","GO2_LOGIT_CHUNK_ROWS"):
    updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ[key])
credit_rule=os.getenv("CREDIT_RULE","grpo")
if credit_rule != "grpo" and not fast_final:
    raise ValueError("Credit writeback requires the audited FAST_FINAL trainer path")
if credit_rule not in ("grpo","winrate","v4"):
    raise ValueError("Unknown CREDIT_RULE "+credit_rule)
for key in ("CREDIT_RULE","WR_BUFFER_STEPS","V4_LABELS","V4_WASTE","V4_SUBMIT","V4_SCALE","V4_BRANCH",
            "GRPO_COMPARE_RUN","GRPO_CONTINUATION","RESUME_CHECKPOINT"):
    if key in os.environ:
        updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ[key])
if os.environ.get("GO2_GATE_ONLY") == "1":
    updates["+"+ray_prefix+".runtime_env.env_vars.GO2_GATE_ONLY"] = json.dumps("1")
if mode in ("CW-GRPO","EG-GRPO"):
    updates["+"+ray_prefix+".runtime_env.env_vars.CW_JUDGE_URL"]=json.dumps(os.environ["CW_JUDGE_URL"])
    updates["+"+ray_prefix+".runtime_env.env_vars.CW_JUDGE_MODEL"]=json.dumps(os.environ["CW_JUDGE_MODEL"])
if fast_final:
    for key in ("GO2_FAST_FINAL","GO2_FAST_EXPORT","GO2_FAST_EXPORT_ONLY","GO2_FAST_OFFLOAD","GO2_PAGED_RETRIEVAL","GO2_GI_MEM_TRACE"):
        updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ.get(key,""))
    offload = os.environ.get("GO2_FAST_OFFLOAD","baseline")
    if offload != "baseline":
        assert offload in ("none","optimizer","both")
        assert offload!="both" or gi and size=="9B"
        updates["actor_rollout_ref.actor.fsdp_config.param_offload"]=str(offload=="both").lower()
        updates["actor_rollout_ref.actor.fsdp_config.optimizer_offload"]=str(offload in ("optimizer","both")).lower()
        if offload!="both":
            updates["actor_rollout_ref.ref.fsdp_config.param_offload"]="false"
if os.environ.get("GO2_FAST_PROFILE"):
    keys=("GO2_FAST_PROFILE","GO2_REMOVE_PADDING","GO2_DYNAMIC_BATCH","GO2_FAST_MTP","GO2_RMPAD_NOW",
          "GO2_FAST_MEM","GO2_FAST_TP")
    for key in keys:
        updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ.get(key,""))
    if os.environ.get("GO2_REMOVE_PADDING")=="1":
        updates["actor_rollout_ref.model.use_remove_padding"]="true"
        updates["actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu"]="1"
        updates["actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu"]="1"
        updates["actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu"]="1"
    if os.environ.get("GO2_DYNAMIC_BATCH")=="1":
        updates["actor_rollout_ref.actor.use_dynamic_bsz"]="true"
        updates["actor_rollout_ref.rollout.log_prob_use_dynamic_bsz"]="true"
        updates["actor_rollout_ref.ref.log_prob_use_dynamic_bsz"]="true"
        updates["actor_rollout_ref.actor.ppo_max_token_len_per_gpu"]="65536"
        updates["actor_rollout_ref.rollout.log_prob_max_token_len_per_gpu"]="65536"
        updates["actor_rollout_ref.ref.log_prob_max_token_len_per_gpu"]="65536"
    if os.environ.get("GO2_NO_OFFLOAD")=="1":
        updates["actor_rollout_ref.actor.fsdp_config.param_offload"]="false"
        updates["actor_rollout_ref.actor.fsdp_config.optimizer_offload"]="false"
        updates["actor_rollout_ref.ref.fsdp_config.param_offload"]="false"
    if os.environ.get("GO2_FAST_MEM"):
        updates["actor_rollout_ref.rollout.gpu_memory_utilization"]=os.environ["GO2_FAST_MEM"]
    if fast_final and gi and os.environ.get("GO2_FAST_MTP")=="1":
        updates["+actor_rollout_ref.rollout.engine_kwargs.vllm.speculative_config"]='{method:mtp,num_speculative_tokens:2}'
        updates["actor_rollout_ref.rollout.disable_log_stats"]="false"
    if os.environ.get("GO2_FAST_TP"):
        updates["actor_rollout_ref.rollout.tensor_model_parallel_size"]=os.environ["GO2_FAST_TP"]
    if os.environ.get("GO2_FAST_GRAPH")=="1":
        assert gi and str(opts["actor_rollout_ref.rollout.free_cache_engine"]).lower()=="false"
        updates["actor_rollout_ref.rollout.enforce_eager"]="false"
master=os.environ.get("GO2_FAST_PROFILE","").startswith("master-v1/")
preflight=master and os.environ.get("GO2_GATE_ONLY")=="1"
if master:
    if gi:
        updates.update({"data.max_prompt_length":"4096","data.truncation":"left"})
    else:
        updates["actor_rollout_ref.rollout.multi_turn.tool_config_path"]=str(root/"code/search_master.yaml")
    if preflight:
        updates["data.train_batch_size"]="8"
        updates["env.rollout.n" if gi else "actor_rollout_ref.rollout.n"]="1"
updates.update({"data.val_files":str(data.with_name("val.parquet")),"data.val_batch_size":"32","data.seed":"42",
"data.filter_overlong_prompts":"True","data.max_prompt_length":"1024","actor_rollout_ref.rollout.multi_turn.max_assistant_turns":"20","trainer.total_epochs":"30","trainer.total_training_steps":"100",
"trainer.test_freq":"20","trainer.save_freq":"10","trainer.val_before_train":"true","actor_rollout_ref.rollout.multi_turn.tool_config_path":str(data.with_name("search.yaml"))})
if credit_rule in ("winrate","v4"):
    updates["trainer.val_before_train"]="false"
if os.getenv("RESUME_CHECKPOINT"):
    updates["trainer.resume_mode"] = "resume_path"
    updates["trainer.resume_from_path"] = os.environ["RESUME_CHECKPOINT"]
    updates["trainer.val_before_train"] = "false"
if os.getenv("GRPO_CHECKPOINT_SMOKE")=="1":
    updates["actor_rollout_ref.actor.ppo_mini_batch_size"]="1"
    updates["actor_rollout_ref.rollout.n"]="4"
    updates["actor_rollout_ref.actor.optim.lr_warmup_steps"]="0"
    updates["actor_rollout_ref.actor.optim.lr_warmup_steps_ratio"]="0"
    updates["data.train_max_samples"]="16"
    updates["data.val_max_samples"]="4"
opts.update(updates)
if mode=="GiGPO":
    from gi_config import modify
    modify(opts,root,partition,work)
args=[f"{key}={value}" for key,value in opts.items()]
config_path=root/"work"/repo/"verl/trainer/config"
with initialize_config_dir(config_dir=str(config_path),version_base=None):
    cfg=compose(config_name="ppo_trainer",overrides=args)
assert cfg.actor_rollout_ref.rollout.max_model_len==65536
assert cfg.data.apply_chat_template_kwargs.enable_thinking
assert cfg.data.train_batch_size==(8 if wire or preflight else 16)
OmegaConf.save(cfg,dest/"RESOLVED_CONFIG.yaml",resolve=True)
(dest/"LAUNCH.json").write_text(json.dumps({"mode":mode,"size":size,"attempt":int(retry),
    "memory_stage":int(memory_stage),"engine":os.environ["GO2_ENGINE"],"overrides":opts},indent=2)+"\n")
sys.stdout.buffer.write(("\0".join(args)+"\0").encode())
