#!/bin/bash
set -euo pipefail
umask 077
cd /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/smoke-v1-20261215
work="$PWD/private/allocation-$SLURM_JOB_ID"
mkdir -p "$work"
squeue -h -j "$SLURM_JOB_ID" -o '%i %T %N %l %S %e' >"$work/schedule.txt" 2>&1 || true
exec bash /persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/resident-4gpu-pool-20261129/keep_four_gpus.sh "$work"
