#!/bin/bash
set -euo pipefail
umask 077
: "${j:?}" "${b:?}" "${w:?}" "${z:?}"
cd "$j"
r="$j/staging/rmpad-diag-20261216"
mkdir -p "$r/evidence"
exec 9>>"$b/reports/SHARED_GPU_RESIDENT/WORKLOAD_227951.lock"
flock -n 9
test "$(squeue -h -j227951 -o '%i %T %N')" = '227951 RUNNING gpu46'
test "$(squeue -h --steps -j227951 -o '%i')" = '227951.batch'
trap 'printf "%s\n" "$?" >"$r/EXIT"' EXIT
export RMPAD_DIAG_WORK="$r"
srun --jobid=227951 --overlap --exact --gres=gpu:1 -N1 -n1 -c12 bash -s <<'GPU_DIAG'
set -euo pipefail
test "$SLURM_JOB_ID" = 227951
printf '%s.%s %s\n' "$SLURM_JOB_ID" "$SLURM_STEP_ID" "$CUDA_VISIBLE_DEVICES" >"$RMPAD_DIAG_WORK/evidence/STEP"
cards="$CUDA_VISIBLE_DEVICES"
[[ "$cards" != *,* ]]
source "$w/deliver/ENV/activate.sh" cw
export CUDA_VISIBLE_DEVICES="$cards"
export PYTHONPATH="$j/code:$j/work/CW-GRPO:$PYTHONPATH"
scratch=$(mktemp -d /tmp/lcd-diag.XXXXXXXX)
[[ "$(findmnt -nr -o FSTYPE -T "$scratch")" =~ ^(ext4|xfs|btrfs)$ ]]
export TMPDIR="$scratch" TRITON_CACHE_DIR="$scratch/triton" TORCHINDUCTOR_CACHE_DIR="$scratch/inductor"
export OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
for dtype in fp32 bf16; do
  printf '%s %s START\n' "$(date -u +%FT%TZ)" "$dtype" >>"$RMPAD_DIAG_WORK/evidence/PHASES.txt"
  "$X" -u code/rmpad_diag.py "$dtype" >"$RMPAD_DIAG_WORK/$dtype.raw" 2>&1
  printf '%s %s END\n' "$(date -u +%FT%TZ)" "$dtype" >>"$RMPAD_DIAG_WORK/evidence/PHASES.txt"
done
GPU_DIAG
