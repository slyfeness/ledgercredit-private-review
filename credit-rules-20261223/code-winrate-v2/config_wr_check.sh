source env.sh
export CUDA_VISIBLE_DEVICES='' GO2_ROOT="$G" GO2_CASE="$W/tmp/config" GO2_MODE=speed GO2_ENGINE=cw
mkdir -p "$GO2_CASE"
settings=$("$py" launch_settings.py)
while IFS= read -r setting;do export "$setting";done <<<"$settings"
export GRPO_COMPARE_RUN="$BASE_RUN"
export GO2_PARSE=native GO2_FAST_FINAL=1 GO2_FAST_PROFILE=master-v1/bench/musique GO2_REMOVE_PADDING=1 GO2_DYNAMIC_BATCH=0 GO2_FAST_MTP=0 GO2_RMPAD_NOW=1 GO2_FAST_MEM="$GRPO_KV_FRACTION" GO2_FAST_TP=1 GO2_FAST_OFFLOAD=baseline GO2_PAGED_RETRIEVAL=1 GO2_FAST_EXPORT=BCP GO2_FAST_EXPORT_ONLY=0 GO2_LOGIT_CHUNK_ROWS=4096
source "$w/deliver/ENV/activate.sh" cw
export RAY_TMPDIR="$W/tmp" TMPDIR="$W/tmp" TMP="$W/tmp" TEMP="$W/tmp"
export LEDGER_ROLLOUT_AUDIT=1
export TRITON_CACHE_DIR="$W/tmp/triton" TORCHINDUCTOR_CACHE_DIR="$W/tmp/inductor"
"$X" configure.py speed 4B 1 3 4 >tmp/config/argv.check
"$X" config_wr_check.py
