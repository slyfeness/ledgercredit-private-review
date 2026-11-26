#!/bin/bash
#SBATCH --job-name=credit-v21-largest
#SBATCH --partition=gre
#SBATCH --account=professors
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125/largest-%j.out
#SBATCH --error=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125/largest-%j.err
set -euo pipefail
umask 077
export CREDIT_SMOKE_ROOT=/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/credit-impl-v21-20261125
export CREDIT_TOKENIZER=/file_storage01/home/weiyu/lanyi/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES=''
export HF_HOME="$CREDIT_SMOKE_ROOT/cache" XDG_CACHE_HOME="$CREDIT_SMOKE_ROOT/cache"
export PYTHONPYCACHEPREFIX="$CREDIT_SMOKE_ROOT/pycache" TMPDIR="$CREDIT_SMOKE_ROOT/tmp"
export OMP_NUM_THREADS=24 MKL_NUM_THREADS=24 TOKENIZERS_PARALLELISM=false
mkdir -p "$CREDIT_SMOKE_ROOT/source-largest" "$TMPDIR"
tar -xzf "$CREDIT_SMOKE_ROOT/source-largest.tar.gz" -C "$CREDIT_SMOKE_ROOT/source-largest"
export PYTHONPATH="$CREDIT_SMOKE_ROOT/source-largest/src:$CREDIT_SMOKE_ROOT/source-largest/scripts"
exec /file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python /persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/credit-impl-v21-20261125/smoke_cpu.py --bundle "$CREDIT_SMOKE_ROOT/smoke_bundle.pt" --model-config "$CREDIT_TOKENIZER" --output "$CREDIT_SMOKE_ROOT/largest-preflight" --hidden-size 32 --chunk-size 32 --threads 24 --preflight-only
