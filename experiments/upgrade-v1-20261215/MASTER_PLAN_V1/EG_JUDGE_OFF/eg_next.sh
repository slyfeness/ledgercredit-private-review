#!/bin/bash
# Invoke on the allocated node only, after the temporary Judge is ready.
set -eu
umask 077
test "$SLURM_JOB_ID" = 227951
export j="$PWD" w="$(dirname "$PWD")" b=/file_storage01/home/weiyu/lanyi
export P="$j/staging/master_plan_v1" GO2_ROOT="$j"
export OUT="$P/EG_JUDGE_OFF" CASE="$j/cases/fast/master-v1/bench/eg-d/EG-GRPO-4B/attempt-1"
test ! -f "$OUT/OUTCOME_OFF.json" || exit 0
export CW_JUDGE_URL="http://127.0.0.1:$1/v1" CW_JUDGE_MODEL="Qwen3.8-27B"
source "$w/deliver/ENV/activate.sh" cw
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export PYTHONPATH="$j/code:$j/work/CW-GRPO:$PYTHONPATH"
exec "$X" "$OUT/outcome_replay.py" replay
