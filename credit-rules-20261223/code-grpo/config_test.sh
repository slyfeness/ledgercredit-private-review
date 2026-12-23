source env.sh
export CUDA_VISIBLE_DEVICES='' GO2_ROOT="$G" GO2_CASE="$W/tmp" GO2_MODE=speed GO2_ENGINE=cw
export GO2_PARSE=native GO2_FAST_FINAL=1 GO2_FAST_PROFILE=master-v1/bench/musique GO2_REMOVE_PADDING=1 GO2_DYNAMIC_BATCH=0 GO2_FAST_MTP=0 GO2_RMPAD_NOW=1 GO2_FAST_MEM=0.60 GO2_FAST_TP=1 GO2_FAST_OFFLOAD=baseline GO2_PAGED_RETRIEVAL=1 GO2_FAST_EXPORT=BCP GO2_FAST_EXPORT_ONLY=0 GO2_LOGIT_CHUNK_ROWS=4096
source "$w/deliver/ENV/activate.sh" cw
export RAY_TMPDIR="$W/tmp" TMPDIR="$W/tmp" TMP="$W/tmp" TEMP="$W/tmp"
export LEDGER_ROLLOUT_AUDIT=1
export TRITON_CACHE_DIR="$W/tmp/triton" TORCHINDUCTOR_CACHE_DIR="$W/tmp/inductor"
"$X" configure.py speed 4B 1 3 4 >tmp/argv.check
"$X" - <<'PY'
import json,os,yaml
from pathlib import Path
w=Path.cwd()
base=yaml.safe_load((Path(os.environ["M"])/"run/RESOLVED_CONFIG.yaml").read_bytes())
cfg=yaml.safe_load((w/"tmp/RESOLVED_CONFIG.yaml").read_bytes())
assert cfg["trainer"]["resume_mode"]=="disable"
assert cfg["trainer"]["test_freq"]==20 and cfg["trainer"]["save_freq"]==10
assert cfg["trainer"]["total_training_steps"]==100
assert cfg["actor_rollout_ref"]["rollout"]["gpu_memory_utilization"]==0.60
assert cfg["actor_rollout_ref"]["actor"]==base["actor_rollout_ref"]["actor"]
assert cfg["algorithm"]==base["algorithm"]
assert cfg["data"]["train_batch_size"]==16 and cfg["actor_rollout_ref"]["rollout"]["n"]==8
print("Hydra confirms GRPO actor fields unchanged, 100 steps, 20-step validation, 10-step checkpoint, KV 0.60")
PY
