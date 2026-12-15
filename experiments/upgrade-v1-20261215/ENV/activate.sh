#!/bin/bash
set -euo pipefail
: "${SLURM_JOB_ID:?Run only inside a CPU job}" "${w:?Set the isolated upgrade directory}"
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 CUDA_VISIBLE_DEVICES='' TRANSFORMERS_OFFLINE=1
export RAY_USAGE_STATS_ENABLED=0 VLLM_NO_USAGE_STATS=1 WANDB_MODE=disabled TOKENIZERS_PARALLELISM=false
export IPYTHONDIR="$w/cache/ipython" MPLCONFIGDIR="$w/cache/mpl"
export FLASHINFER_WORKSPACE_BASE="$w/cache/flashinfer" TRITON_CACHE_DIR="$w/cache/triton" TORCH_EXTENSIONS_DIR="$w/cache/torch" SGLANG_CACHE_DIR="$w/cache/sglang"
export TMPDIR="$w/tmp" XDG_CACHE_HOME="$w/cache"
case "$1" in
 cw) libs="$b/envs/successful_phase05_20261007/lib/python3.11/site-packages/nvidia"
     export LD_LIBRARY_PATH="$(echo "$w"/cwnv/nvidia/*/lib "$libs"/*/lib | tr " " ":"):$w/cwtorch/torch/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
     export PYTHONPATH="$w/cwtorch:$w/cwtorchaux:$w/cwnv:$w/cwkern:$w/cwplus:$w/vendor:$w/cwsite:$w/work/CW-GRPO" ;;
 gi) export PYTHONPATH="$w/gigym:$w/vendor:$w/work/verl-agent" ;;
 *) exit 2 ;;
esac
export PATH="$w/$1/bin:$w/vendor/bin:$PATH"
export X="$w/$1/bin/python"
