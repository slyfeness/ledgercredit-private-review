#!/bin/bash
set -euo pipefail
umask 077
ctl=$1
export V22_ROOT=$2
export V21_ROOT=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125
v211=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v211-20261126
export CREDIT_TOKENIZER=/file_storage01/home/weiyu/lanyi/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_DATASETS_OFFLINE=1 CUDA_VISIBLE_DEVICES='' WANDB_MODE=offline
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
run="$V22_ROOT/runtime-$SLURM_ARRAY_TASK_ID"
mkdir -p "$run/source" "$run/cache" "$run/tmp"
export HF_HOME="$run/cache" XDG_CACHE_HOME="$run/cache" PYTHONPYCACHEPREFIX="$run/pycache" TMPDIR="$run/tmp"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false
cd "$V22_ROOT"
sha256sum -c "$ctl/SMOKE_SHA256SUMS"
tar -xzf "$V22_ROOT/source_v22.tar.gz" -C "$run/source"
export PYTHONPATH="$run/source/src:$run/source/scripts:$v211"
modes=(C_W C_W_v211)
exec /file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python "$ctl/smoke_v22.py" "${modes[$SLURM_ARRAY_TASK_ID]}"
