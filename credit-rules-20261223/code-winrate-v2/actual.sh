#!/bin/bash
set -euo pipefail
umask 077
export b=/file_storage01/home/weiyu/lanyi
export w="$b/projects/ledger-grpo-pilot/upgrade-v1-20261215"
export d="$w/deliver" GO2_ROOT="$w/gpu-go2-fix2"
export GO2_CASE="$1" GO2_ENGINE="$2" GO2_MODE="$3"
export GO2_PARSE=native GO2_FAST_FINAL=1 GO2_FAST_PROFILE=master-v1/bench/musique GO2_REMOVE_PADDING=1 GO2_DYNAMIC_BATCH=0 GO2_FAST_MTP=0 GO2_RMPAD_NOW=1 GO2_FAST_MEM="$GRPO_KV_FRACTION" GO2_FAST_TP=1 GO2_FAST_OFFLOAD=baseline GO2_LOGIT_CHUNK_OVERRIDE=4096 GO2_PAGED_RETRIEVAL=1 GO2_FAST_EXPORT=BCP GO2_FAST_EXPORT_ONLY=0 HF_HOME="$Z/cache" HF_HUB_OFFLINE=1
size="$4"
attempt="$5"
memory_stage="$6"
pair="$7"
test "$SLURM_JOB_ID" = 246580
for i in {1..30}; do [[ -d "$GO2_CASE" ]] && break; sleep 1; done
test -d "$GO2_CASE"
printf '%s.%s\n' "$SLURM_JOB_ID" "$SLURM_STEP_ID" >"$GO2_CASE/STEP"
date -u +%FT%TZ >"$GO2_CASE/START"
(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=timestamp,index,memory.used --format=csv,noheader,nounits -l 2) >"$GO2_CASE/gpu.csv" &
monitor_pid=$!
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,uuid --format=csv,noheader >"$GO2_CASE/gpu-index.csv"
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=timestamp,gpu_uuid,pid,used_memory --format=csv,noheader,nounits -l 2 >"$GO2_CASE/gpu-process.csv" &
app_pid=$!
trap 'kill "$app_pid" "$monitor_pid" 2>/dev/null || true' EXIT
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
if [[ "${GO2_RMPAD_NOW:-}" == 1 && -n "${GO2_LOGIT_CHUNK_OVERRIDE:-}" ]]; then
  export GO2_LOGIT_CHUNK_ROWS="$GO2_LOGIT_CHUNK_OVERRIDE"
fi
if [[ "$GO2_ENGINE" == cw ]]; then repo=CW-GRPO; else repo=verl-agent; fi
if [[ "$GO2_ENGINE" == cw ]]; then
  projection_source=verl/workers/rollout/sglang_rollout/sglang_rollout.py
else
  projection_source=agent_system/multi_turn_rollout/rollout_loop.py
fi
printf '%s\n' "${GO2_PARSE:-thinking_suffix}" > "$GO2_CASE/PARSE.txt"
if [[ "${GO2_PARSE:-}" == native ]]; then
    src="$GO2_ROOT/work/$repo/$projection_source"
    ! grep -qF 'action_after_thinking' "$src"
    sha256sum "$src" > "$GO2_CASE/NATIVE_ACTION_SOURCE.sha256"
else
    sha256sum "$GO2_ROOT/work/$repo/$projection_source" "$GO2_ROOT/code/go2_thinking_boundary.py" > "$GO2_CASE/THINK_BOUNDARY_SOURCE.sha256"
fi

export PYTHONPATH="$Z:$GO2_ROOT/code:$GO2_ROOT/work/$repo:$PYTHONPATH"
if [[ "$GO2_MODE" == GiGPO ]]; then
    export PYTHONPATH="$GO2_ROOT/code:$GO2_ROOT/work/CW-GRPO:$w/gigym:$GO2_ROOT/work/verl-agent:$PYTHONPATH"
    export PYTHONDONTWRITEBYTECODE=1
fi
export WIRE_ATTEMPT="$GO2_CASE" WIRE_MODE="$GO2_MODE"
export CUDA_DEVICE_ORDER=PCI_BUS_ID OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 HYDRA_FULL_ERROR=1
export RAY_DEDUP_LOGS=0 VLLM_NO_USAGE_STATS=1 WANDB_MODE=disabled
tmp_free=$(df -B1 --output=avail /tmp | awk 'NR==2 {print $1}')
[[ "$tmp_free" =~ ^[0-9]+$ ]] || { echo "Cannot read /tmp free bytes" >&2; exit 1; }
cache_root=/tmp
reason=default
if (( tmp_free < 8*1024*1024*1024 )); then
    cache_root=/dev/shm
    reason=low_space
elif [[ "$GO2_CASE" == *-1 ]]; then
    # The queue uses different timestamps for attempts 0 and 1.
    previous=$(awk '/ QUEUE_STARTED / {p=""} / RETRYING_PREUPDATE_FAILURE / {p=$NF}
                    END {sub(/^logs=/,"",p); sub(/\/train\.raw$/,"",p); print p}' "$W/control.log")
    if [[ "$previous" == "$W"/run-*-0 && -f "$previous/NODE_LOCAL_CACHE" ]] &&
       grep -q ' reason=low_space$' "$previous/NODE_LOCAL_CACHE"; then
        cache_root=/dev/shm
        reason=low_space_retry
    else
        reason=retry
    fi
elif [[ -f "$W/LOCAL_TMP_SHM" ]]; then
    cache_root=/dev/shm
    reason=manual
fi

finish_cache() {
    local rc=$1
    if [[ "$rc" != 0 || ! -s "$GO2_CASE/TRAIN_DONE" ]] || [[ "$(cat "$GO2_CASE/TRAIN_DONE")" != 100 ]]; then
        printf 'CACHE_RETAINED exit=%s path=%s\n' "$rc" "$localdir" >>"$GO2_CASE/ALERT"
    elif [[ "$cache_root" == /dev/shm ]]; then
        if [[ "$localdir" =~ ^/dev/shm/go2\.[[:alnum:]]{8}$ && -d "$localdir" && -O "$localdir" && ! -L "$localdir" &&
              "$(readlink -f -- "$localdir")" == "$localdir" && "$(stat -c '%d:%i' -- "$localdir")" == "$cache_id" ]] &&
           rm -rf --one-file-system -- "$localdir"; then
            return 0
        fi
        printf 'CACHE_CLEANUP_FAILED path=%s\n' "$localdir" >>"$GO2_CASE/ALERT"
    fi
}
localdir=$(mktemp -d "$cache_root/go2.XXXXXXXX")
trap 'rc=$?; kill "$app_pid" "$monitor_pid" 2>/dev/null || true; finish_cache "$rc"' EXIT
cache_id=$(stat -c '%d:%i' -- "$localdir")
printf '%s\ntmp_free_bytes=%s reason=%s\n' "$localdir" "$tmp_free" "$reason" >"$GO2_CASE/NODE_LOCAL_CACHE"
[[ "$(findmnt -nr -o FSTYPE -T "$localdir")" =~ ^(ext4|xfs|btrfs|tmpfs)$ ]]
export RAY_TMPDIR="$localdir" TMPDIR="$localdir" TMP="$localdir" TEMP="$localdir"
export TRITON_CACHE_DIR="$localdir/triton" TORCHINDUCTOR_CACHE_DIR="$localdir/inductor"
if [[ "$(printenv GRPO_CKPT_DIAG || true)" == 1 && -d "$GRPO_DIAG_TRITON_DIR" && -O "$GRPO_DIAG_TRITON_DIR" && ! -L "$GRPO_DIAG_TRITON_DIR" ]];then export TRITON_CACHE_DIR="$GRPO_DIAG_TRITON_DIR";fi
export FLASHINFER_WORKSPACE_BASE="$localdir/flashinfer" SGLANG_CACHE_DIR="$localdir/sglang"
export SGLANG_PORT=$((20100 + SLURM_STEP_ID * 16 % 8000))
mkdir -p "$TRITON_CACHE_DIR" "$TORCHINDUCTOR_CACHE_DIR"
"$X" "$Z/configure.py" "$GO2_MODE" "$size" "$attempt" "$memory_stage" "$gpu_count" >"$GO2_CASE/argv"
mapfile -d '' -t argv <"$GO2_CASE/argv"
cd "$Z"
"$X" -u -m verl.trainer.main_ppo --config-path="$PWD/verl/trainer/config" "${argv[@]}"
