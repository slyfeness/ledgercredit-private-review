#!/bin/bash
set -euo pipefail
umask 077
export b=/file_storage01/home/weiyu/lanyi
export w="$b/projects/ledger-grpo-pilot/upgrade-v1-20261215"
export d="$w/deliver" GO2_ROOT="$w/gpu-go2-fix2"
export GO2_CASE="$1" GO2_ENGINE="$2" GO2_MODE="$3"
size="$4"
attempt="$5"
memory_stage="$6"
pair="$7"
test "$SLURM_JOB_ID" = 227951
printf '%s.%s\n' "$SLURM_JOB_ID" "$SLURM_STEP_ID" >"$GO2_CASE/STEP"
date -u +%FT%TZ >"$GO2_CASE/START"
(nvidia-smi --id=1,2,3,7 --query-gpu=timestamp,index,memory.used --format=csv,noheader,nounits -l 2) >"$GO2_CASE/gpu.csv" &
monitor_pid=$!
trap 'kill "$monitor_pid" 2>/dev/null || true' EXIT
visible="$CUDA_VISIBLE_DEVICES"
IFS=, read -r -a allocated <<<"$visible"
test "${#allocated[@]}" = 4
if [[ "$pair" == "two" ]]; then
  visible="${allocated[0]},${allocated[1]}"
  gpu_count=2
else
  gpu_count=4
fi
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy ROCR_VISIBLE_DEVICES HIP_VISIBLE_DEVICES
source "$d/ENV/activate.sh" "$GO2_ENGINE"
export CUDA_VISIBLE_DEVICES="$visible" LEDGER_ROLLOUT_AUDIT=1 GO2_LOGIT_CHUNK_ROWS=0
if [[ "$memory_stage" == 3 ]]; then export GO2_LOGIT_CHUNK_ROWS=1024; fi
if [[ "$GO2_ENGINE" == cw ]]; then repo=CW-GRPO; else repo=verl-agent; fi
export PYTHONPATH="$GO2_ROOT/code:$GO2_ROOT/work/$repo:$PYTHONPATH"
export WIRE_ATTEMPT="$GO2_CASE" WIRE_MODE="$GO2_MODE"
export CUDA_DEVICE_ORDER=PCI_BUS_ID OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 HYDRA_FULL_ERROR=1
export RAY_DEDUP_LOGS=0 VLLM_NO_USAGE_STATS=1 WANDB_MODE=disabled
localdir=$(mktemp -d /tmp/go2.XXXXXXXX)
[[ "$(findmnt -nr -o FSTYPE -T "$localdir")" =~ ^(ext4|xfs|btrfs)$ ]]
export RAY_TMPDIR="$localdir" TMPDIR="$localdir" TMP="$localdir" TEMP="$localdir"
export TRITON_CACHE_DIR="$localdir/triton" TORCHINDUCTOR_CACHE_DIR="$localdir/inductor"
export FLASHINFER_WORKSPACE_BASE="$localdir/flashinfer" SGLANG_CACHE_DIR="$localdir/sglang"
export SGLANG_PORT=$((31000 + SLURM_STEP_ID * 64 % 17000))
mkdir -p "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR"
printf '%s\n' "$localdir" >"$GO2_CASE/NODE_LOCAL_CACHE"
"$X" "$GO2_ROOT/code/configure.py" "$GO2_MODE" "$size" "$attempt" "$memory_stage" "$gpu_count" >"$GO2_CASE/argv"
mapfile -d '' -t argv <"$GO2_CASE/argv"
cd "$GO2_ROOT/work/$repo"
"$X" -u -m verl.trainer.main_ppo --config-path="$PWD/verl/trainer/config" "${argv[@]}"
