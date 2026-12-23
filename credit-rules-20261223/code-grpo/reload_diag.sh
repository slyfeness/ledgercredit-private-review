source env.sh
export PYTHONPATH="$W" OUTCOME GRPO_KV_FRACTION=0.60 GRPO_CHECKPOINT_SMOKE=1 GRPO_CKPT_DIAG=1
export RESUME_CHECKPOINT="$W/ckpt-smoke/global_step_1"
export GRPO_DIAG_TRITON_DIR="$(cat ckpt-smoke/NODE_LOCAL_CACHE)/triton"
test "$SLURM_JOB_ID" = 246580
test -s "$RESUME_CHECKPOINT/RESUME_READY.json"
test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)"
mkdir -m700 "$W/ckpt-smoke-reload"
bash protect.sh
bash actual.sh "$W/ckpt-smoke-reload" cw speed 4B 1 3 four >ckpt-smoke-reload/train.raw 2>&1
test -s ckpt-smoke-reload/RELOAD_DIAG.json
