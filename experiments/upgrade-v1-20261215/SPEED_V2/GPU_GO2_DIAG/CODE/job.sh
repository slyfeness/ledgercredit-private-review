#!/bin/bash
set -euo pipefail
umask 077
cd "$z"
test "$SLURM_JOB_ID" = 227951
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy ROCR_VISIBLE_DEVICES HIP_VISIBLE_DEVICES
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID
cards="$CUDA_VISIBLE_DEVICES"
IFS=, read -ra values <<<"$cards"
test "${#values[@]}" = 2
echo "$SLURM_JOB_ID.$SLURM_STEP_ID $cards" >>log/allocation.txt
echo "$cards" | cmp -s - log/cards || { if test -f log/cards; then exit 73; fi; echo "$cards" >log/cards; }
date -u
export GO2_ROOT=$z GO2_ENGINE=cw GO2_MODE=speed GO2_LOGIT_CHUNK_ROWS=1024 LEDGER_ROLLOUT_AUDIT=1
export RAY_DEDUP_LOGS=0 VLLM_NO_USAGE_STATS=1 WANDB_MODE=disabled HYDRA_FULL_ERROR=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
function cleanup_retriever {
    if test -n "${rp:-}"; then
        kill -TERM "$rp" 2>/dev/null || true
        wait "$rp" || true
        rp=''
    fi
}
trap cleanup_retriever EXIT
function invoke {
    local phase=$1
    export GO2_CASE=$z/cases/$phase
    mkdir -p "$GO2_CASE"
    local localdir
    localdir=$(mktemp -d /tmp/lcd.XXXXXXXX)
    [[ "$(findmnt -nr -o FSTYPE -T "$localdir")" =~ ^(ext4|xfs|btrfs)$ ]]
    export RAY_TMPDIR="$localdir" TMPDIR="$localdir" TMP="$localdir" TEMP="$localdir"
    export TRITON_CACHE_DIR=$localdir/triton TORCHINDUCTOR_CACHE_DIR=$localdir/inductor FLASHINFER_WORKSPACE_BASE=$localdir/flashinfer SGLANG_CACHE_DIR=$localdir/sglang
    export SGLANG_PORT=$((30500 + SLURM_STEP_ID * 64 % 16000 + RANDOM%24))
    echo "$localdir" >"$GO2_CASE/NODE_LOCAL_CACHE"
    echo "$(date -u +%FT%TZ) START $phase" >>log/progress
    (
    source "$d/ENV/activate.sh" cw
    export CUDA_VISIBLE_DEVICES="$cards" TMPDIR="$localdir" TRITON_CACHE_DIR=$localdir/triton TORCHINDUCTOR_CACHE_DIR=$localdir/inductor FLASHINFER_WORKSPACE_BASE=$localdir/flashinfer SGLANG_CACHE_DIR=$localdir/sglang
    export PYTHONPATH="$z/code:$z/work/CW-GRPO:$PYTHONPATH"
    export WIRE_ATTEMPT="$GO2_CASE" WIRE_MODE=speed
    "$X" "$z/code/configure.py" speed 4B 1 3 2 >"$GO2_CASE/argv"
    mapfile -d '' -t argv <"$GO2_CASE/argv"
    cd "$z/work/CW-GRPO"
    "$X" -u -m verl.trainer.main_ppo --config-path="$PWD/verl/trainer/config" "${argv[@]}"
    ) > "$GO2_CASE/train-$SLURM_STEP_ID.log" 2>&1
    echo "$(date -u +%FT%TZ) END $phase" >>log/progress
}
if [[ "$1" = AC ]]; then
    if ! test -f data/A01.pt || ! test -f data/A23.pt; then
        export TMPDIR="$z/tmp" HF_HOME="$w/cache" XDG_CACHE_HOME="$w/cache"
        if curl --noproxy '*' -fsS --max-time 1 http://127.0.0.1:8000/openapi.json >/dev/null 2>&1; then exit 78; fi
        "$b/envs/retrieval_e5_20261211/bin/python" -u "$z/code/retrieve_gpu.py" \
            "$z/work/CW-GRPO/examples/sglang_multiturn/search_r1_like/local_dense_retriever/retrieval_server.py" \
            "$b/data/searchr1_wiki18_e5" >log/retrieve-$SLURM_STEP_ID.log 2>&1 &
        rp=$!
        for i in {1..150}; do
            kill -0 "$rp"
            if curl --noproxy '*' -fsS --max-time 2 http://127.0.0.1:8000/openapi.json >/dev/null 2>&1; then break; fi
            sleep 4
        done
        curl --noproxy '*' -fsS --max-time 45 -H "Content-Type: application/json" -d '{"queries":["Synthetic retrieval initialization query"],"topk":3,"return_scores":true}' http://127.0.0.1:8000/retrieve | python3 -S -c 'import json,sys; assert len(json.load(sys.stdin)["result"][0])==3'
        for phase in A01 A23; do
            if ! test -e "data/$phase.pt"; then invoke "$phase"; test -s "data/$phase.pt"; fi
        done
        cleanup_retriever
    fi
    invoke C
    test -s data/selection.json
    echo AC_OK
fi
