#!/bin/bash
set -eu
export b=/file_storage01/home/weiyu/lanyi
export w="$b/projects/ledger-grpo-pilot/upgrade-v1-20261215"
export z="$w/gpu-go2-diag" j="$w/gpu-go2-fix2"
test "$SLURM_JOB_ID" = 227951
cards="${CUDA_VISIBLE_DEVICES:-}"
source "$w/deliver/ENV/activate.sh" cw
export CUDA_VISIBLE_DEVICES="$cards"
export PYTHONPATH="$j/code:$j/work/CW-GRPO:$PYTHONPATH"
localcache=$(mktemp -d /tmp/go2pack.XXXXXXXX)
[[ "$(findmnt -nr -o FSTYPE -T "$localcache")" =~ ^(ext4|xfs|btrfs)$ ]]
export TMPDIR="$localcache" TRITON_CACHE_DIR="$localcache/triton" TORCHINDUCTOR_CACHE_DIR="$localcache/inductor"
export OMP_NUM_THREADS=2 TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
cd "$j"
case "$1" in
  cpu) export CUDA_VISIBLE_DEVICES=""; exec "$X" -u code/test_rmpad_cpu_exact.py ;;
  rmpad|dynamic) exec "$X" -u code/fast_rmpad_check.py "$1" ;;
  short) exec "$X" -u code/rmpad_short_gpu.py ;;
  mtp-reference) exec "$X" -u code/fast_mtp_reference.py "$2" ;;
  *) exit 64 ;;
esac
