#!/bin/bash
#SBATCH --job-name=credit-v211-cpu
#SBATCH --partition=gre
#SBATCH --account=professors
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --array=0-2
#SBATCH --output=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v211-20261126/smoke-%A_%a.out
#SBATCH --error=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v211-20261126/smoke-%A_%a.err
set -euo pipefail
umask 077
export V211_ROOT=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v211-20261126
export V21_ROOT=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125
export CREDIT_TOKENIZER=/file_storage01/home/weiyu/lanyi/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
run="$V211_ROOT/runtime-$SLURM_ARRAY_TASK_ID"
mkdir -p "$run/source" "$run/cache" "$run/tmp"
export HF_HOME="$run/cache" XDG_CACHE_HOME="$run/cache" PYTHONPYCACHEPREFIX="$run/pycache" TMPDIR="$run/tmp"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false
tar -xzf "$V211_ROOT/source_v211.tar.gz" -C "$run/source"
export PYTHONPATH="$run/source/src:$run/source/scripts"
modes=(C_W A_eff D)
exec /file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python "$V211_ROOT/smoke_v211.py" "${modes[$SLURM_ARRAY_TASK_ID]}"
