source env.sh
export PYTHONPATH="$W" OUTCOME GRPO_KV_FRACTION=0.60 GRPO_CHECKPOINT_SMOKE=1
test "$SLURM_JOB_ID" = 246580
test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)"
if ! test -d "$W/ckpt-smoke";then mkdir -m700 "$W/ckpt-smoke";fi
bash protect.sh
sha256sum dualmem.py
bash actual.sh "$W/ckpt-smoke" cw speed 4B 1 3 four >ckpt-smoke/train.raw 2>&1
test -s ckpt-smoke/CHECKPOINT_OK.json
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,memory.used --format=csv
