#!/bin/bash
#SBATCH --job-name=credit-v21-smoke
#SBATCH --partition=gre
#SBATCH --account=professors
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=06:00:00
#SBATCH --output=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125/smoke-%j.out
#SBATCH --error=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125/smoke-%j.err
set -euo pipefail
umask 077
export CREDIT_SMOKE_ROOT=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125
export CREDIT_TOKENIZER=/file_storage01/home/weiyu/lanyi/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
export HF_HOME="$CREDIT_SMOKE_ROOT/cache" XDG_CACHE_HOME="$CREDIT_SMOKE_ROOT/cache"
export PYTHONPYCACHEPREFIX="$CREDIT_SMOKE_ROOT/pycache" TMPDIR="$CREDIT_SMOKE_ROOT/tmp"
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK" MKL_NUM_THREADS="$SLURM_CPUS_PER_TASK" TOKENIZERS_PARALLELISM=false
mode="$1"
shift
source="$CREDIT_SMOKE_ROOT/source-main-v1"
if [ "$mode" = freeze ]; then
  mkdir -p "$source"
  tar -xzf "$CREDIT_SMOKE_ROOT/source-main-v1.tar.gz" -C "$source"
fi
export PYTHONPATH="$source/src:$source/scripts"
common=(--bundle "$CREDIT_SMOKE_ROOT/smoke_bundle.pt" --model-config "$CREDIT_TOKENIZER" --old-probs "$CREDIT_SMOKE_ROOT/frozen_old_probs.pt" --hidden-size 32 --chunk-size 32 --threads "$SLURM_CPUS_PER_TASK")
if [ "$mode" = freeze ]; then
  extra=(--freeze-only)
else
  extra=(--presets "$@")
fi
exec /file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python /persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/credit-impl-v21-20261125/smoke_cpu_v2.py "${common[@]}" --output "$CREDIT_SMOKE_ROOT/smoke-$mode" "${extra[@]}"
