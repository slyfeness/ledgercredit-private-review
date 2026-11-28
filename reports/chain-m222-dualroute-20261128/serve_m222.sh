#!/bin/bash
set -euo pipefail
umask 077
ctl=$1
work=$2
base=/file_storage01/home/weiyu/lanyi
project=$(dirname "$work")
legacy=/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control
old="$project/chain-m21-reverify-20261127"
prior="$project/chain-m22-groundtruth-20261128"
old_ctl="$legacy/chain-v113.4PU6DA"
compare_ctl="$legacy/chain-model-compare.X5FstU"
model="$base/models/Qwen3.5-27B"
model_name=Qwen3.5-27B
shared="$base/reports/SHARED_GPU_RESIDENT"
local_env="$legacy/probe_m1m2/m2-v61-full.7U7YVl/m2_v61_full/local_env.sh"
python="$base/envs/successful_phase05_20261007/bin/python"
run="$work/serving"
recovery="$work/recovery"
test -s "$work/DESIGN_PREFLIGHT.json"
mkdir "$run" "$recovery"
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8
export SLURM_STEP_ID="${SLURM_STEP_ID:-batch}"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_DATASETS_OFFLINE=1
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
export PYTHONPATH="$ctl/code:$legacy/chain-v16-four.rztlUC:$legacy/chain-v16-four.rztlUC/reference:$legacy/chain-v151.N2tnB0:$legacy/chain-v14.Fb9f99:$legacy/chain-v14.Fb9f99/reference:$legacy/chain-v136.8aK4om:$legacy/chain-v114-v121.209wlJ"
cd "$ctl"
sha256sum -c SHA256SUMS
sha256sum -c CODE_SHA256SUMS
sha256sum -c PROMPT_SHA256SUMS
(cd "$work/audit"; sha256sum -c SHA256SUMS)
"$python" -B -m unittest discover -s code -p 'test*.py'
test -r "$old/recovery/restore_fixed_ports.sh"
printf 'Acquiring shared allocation lock.
'
exec 9>>"$shared/WORKLOAD_$SLURM_JOB_ID.lock"
flock 9
printf 'job_id=%s
node=%s
gpus=%s
started_utc=%s
' "$SLURM_JOB_ID" "$SLURMD_NODENAME"        "${SLURM_JOB_GPUS:-unknown}" "$(date -u +%FT%TZ)" >"$shared/READY_${SLURM_JOB_ID}.txt"

wait_gpus_free() {
    local pids i
    for ((i=1;i<=60;i++)); do
        pids=$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits) || return 1
        if test -z "$pids"; then return 0; fi
        sleep 2
    done
    return 1
}

set +e
(
    set -e
    wait_gpus_free
    source "$local_env" "$run"
    IFS=',' read -r -a devices <<<"$CUDA_VISIBLE_DEVICES"
    test "${#devices[@]}" -eq 4
    mapfile -t ports < <("$PY" -c 'import socket; s=[socket.socket() for _ in range(4)]; [x.bind(("127.0.0.1",0)) for x in s]; [print(x.getsockname()[1]) for x in s]')
    test "${#ports[@]}" -eq 4
    PIDS=()
    URLS=()
    cleanup_qwen() {
        for server in "${PIDS[@]}"; do kill -TERM -- "-$server" 2>/dev/null || true; done
        for server in "${PIDS[@]}"; do wait "$server" 2>/dev/null || true; done
    }
    trap cleanup_qwen EXIT
    trap 'exit 143' TERM
    for i in 0 1 2 3; do
        path="$run/replica-$i"
        mkdir "$path"
        port="${ports[$i]}"
        device="${devices[$i]}"
        cmd=("$PY" -m vllm.entrypoints.openai.api_server --model "$model" --served-model-name "$model_name"
            --host 127.0.0.1 --port "$port" --tensor-parallel-size 1 --dtype bfloat16 --language-model-only
            --enable-prefix-caching --max-model-len 32768 --reasoning-parser qwen3 --generation-config vllm
            --gpu-memory-utilization 0.90 --max-num-seqs 32 --max-num-batched-tokens 8192)
        printf '%q ' "${cmd[@]}" >"$path/launch.txt"
        printf '\n' >>"$path/launch.txt"
        CUDA_VISIBLE_DEVICES="$device" VLLM_CACHE_ROOT="$path/vllm" TRITON_CACHE_DIR="$path/triton" \
            TORCHINDUCTOR_CACHE_DIR="$path/inductor" setsid "${cmd[@]}" 9>&- >"$path/server.log" 2>&1 &
        PIDS+=("$!")
        URLS+=("http://127.0.0.1:$port/v1")
    done
    ready=0
    for attempt in $(seq 1 240); do
        ready=0
        for i in 0 1 2 3; do
            kill -0 "${PIDS[$i]}"
            if curl -q --noproxy '*' -fsS --max-time 2 "${URLS[$i]}/models" >"$run/replica-$i/models.json" 2>/dev/null; then
                ready=$((ready+1))
            fi
        done
        if test "$ready" = 4; then break; fi
        sleep 5
    done
    test "$ready" = 4
    "$PY" - "$run" "$model_name" "${URLS[@]}" <<'PY'
import json,os,sys
from pathlib import Path
p,model,*urls=sys.argv[1:]
root=Path(p)
for i in range(4):
    assert model in {x["id"] for x in json.loads((root/f"replica-{i}"/"models.json").read_bytes())["data"]}
(root/"SERVICE.json").write_text(json.dumps(dict(job=os.environ["SLURM_JOB_ID"],step=os.environ["SLURM_STEP_ID"],
    model=model,replicas=4,tp=1,context=32768,precision="BF16",endpoints=urls))+"\n")
PY
    printf 'All four Qwen TP1 replicas are ready. Verifying the configured serving models.\n'
    common=(--root "$work" --project "$project" --calibration "$prior/calibration" --service "$run/SERVICE.json" --m22 "$prior")
    printf '%s' '{"models_ready":4}' >"$work/READY.json"
    echo 'Four Qwen replicas are ready. Stage 1 will issue only misses in the frozen P cache.'
    "$PY" -B "$ctl/code/m22_runner.py" stage1 "${common[@]}"
    "$PY" -B "$ctl/code/m22_runner.py" replay1 "${common[@]}"
    for cohort in old50 prior60 dev50_new; do
        cp "$work/$cohort/REPLAY.json" "$work/$cohort/REPLAY_ROUND1.json"
    done
    "$PY" -B "$ctl/code/m22_runner.py" replay1 "${common[@]}"
    set +e
    "$PY" -B "$ctl/code/m22_design_gate.py" "$work" "$prior/calibration" --dual
    gate=$?
    set -e
    "$PY" -B "$ctl/code/m222_design271.py" "$work/audit" "$work" "$work/DESIGN271_DIAGNOSTIC.json"
    "$PY" -B "$ctl/code/m222_credit_ab.py" "$work" "$project" "$prior/calibration" "$work/AB_CREDIT_COMPARE.json"
    test "$gate" = 0 || exit "$gate"
    if ! test -s "$work/holdout50/HOLDOUT50_COHORT_MANIFEST.json"; then
        echo 'SAGE archived identity index unavailable. Holdout gate remains closed.' >"$work/HOLDOUT_BLOCKER.txt"
        exit 41
    fi
    "$PY" -B "$ctl/code/m22_runner.py" stage2 "${common[@]}"
    "$PY" -B "$ctl/code/m22_runner.py" replay2 "${common[@]}"
)
status=$?
set -e
printf '%s\n' "$status" >"$run/RUN_EXIT"
printf 'Workload exit %s. Restoring prior gpt-oss service.\n' "$status"
wait_gpus_free
restore="$recovery/restored_oss"
mkdir "$restore"
setsid bash "$old/recovery/restore_fixed_ports.sh" "$old_ctl" "$restore" 32768 9>&- >"$restore/service.log" 2>&1 &
oss_pid=$!
trap 'kill -TERM -- "-$oss_pid" 2>/dev/null || true; wait "$oss_pid" 2>/dev/null || true' EXIT
trap 'exit 143' TERM
for attempt in $(seq 1 220); do
    kill -0 "$oss_pid"
    if test -s "$restore/SERVICE_RECEIPT.json"; then break; fi
    sleep 4
done
test -s "$restore/SERVICE_RECEIPT.json"
if "$python" "$compare_ctl/verify_oss_restore.py" "$restore"; then
    if "$python" "$ctl/code/m222_handoff_receipt.py" "$work" "$restore" "$status"; then
        echo 'Restored four original gpt-oss ports and passed 4/4 completions.'
    else
        echo 'Restore smoke passed; check the handoff metadata writer.' >&2
    fi
else
    echo 'Restore smoke did not pass; service kept up for diagnosis.' >&2
fi
flock -u 9
exec 9>&-
while kill -0 "$oss_pid" 2>/dev/null; do
    sleep 15 &
    wait "$!"
done
wait "$oss_pid"
