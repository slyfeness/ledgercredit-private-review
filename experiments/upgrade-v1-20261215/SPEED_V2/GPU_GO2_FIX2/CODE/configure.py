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
wire=mode!="speed"
gi=os.environ["GO2_ENGINE"]=="gi"
name=mode if wire else ("GiGPO" if gi else "GRPO")
repo="verl-agent" if gi else "CW-GRPO"
model=next((base/"models").glob("Qwen3.5-4B--*")) if size=="4B" else base/"models/Qwen3.5-9B"
partition=work/("wiring227951" if wire else "speed227951")
data=partition/f"train-{repo}.parquet"
assert (model/"config.json").is_file() and data.is_file()
saved=work/"think10k-cpu/evidence/CONFIG"/f"{name}.argv"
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
    if mode=="CW-GRPO":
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
if os.environ.get("GO2_GATE_ONLY") == "1":
    updates["+"+ray_prefix+".runtime_env.env_vars.GO2_GATE_ONLY"] = json.dumps("1")
if mode=="CW-GRPO":
    updates["+"+ray_prefix+".runtime_env.env_vars.CW_JUDGE_URL"]=json.dumps(os.environ["CW_JUDGE_URL"])
    updates["+"+ray_prefix+".runtime_env.env_vars.CW_JUDGE_MODEL"]=json.dumps(os.environ["CW_JUDGE_MODEL"])
opts.update(updates)
args=[f"{key}={value}" for key,value in opts.items()]
config_path=root/"work"/repo/"verl/trainer/config"
with initialize_config_dir(config_dir=str(config_path),version_base=None):
    cfg=compose(config_name="ppo_trainer",overrides=args)
assert cfg.actor_rollout_ref.rollout.max_model_len==65536
assert cfg.data.apply_chat_template_kwargs.enable_thinking
assert cfg.data.train_batch_size==(8 if wire else 16)
OmegaConf.save(cfg,dest/"RESOLVED_CONFIG.yaml",resolve=True)
(dest/"LAUNCH.json").write_text(json.dumps({"mode":mode,"size":size,"attempt":int(retry),
    "memory_stage":int(memory_stage),"engine":os.environ["GO2_ENGINE"],"overrides":opts},indent=2)+"\n")
sys.stdout.buffer.write(("\0".join(args)+"\0").encode())
