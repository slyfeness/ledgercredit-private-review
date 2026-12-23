#!/bin/bash
set -euo pipefail
umask 077
root="$1"
mode="$2"
case "$mode" in base|mtp) ;; *) exit 2 ;; esac
cache_root="${M2_CACHE_ROOT:?}"
spec=()
if test "$mode" = mtp; then
    spec=(--speculative-config '{"method": "qwen3_5_mtp", "num_speculative_tokens": 2}')
fi
base="${M2_BASE:?}"
model="${M2_MODEL_PATH:-$base/models/Qwen3.8-27B}"
env_script="$(dirname "$0")/local_env.sh"
runtime="$root/runtime"
control="$(dirname "$0")"
test "$SLURM_JOB_ID" = "$3"
test ! -e "$root/STOP_M2IND"
mkdir "$runtime"
source "$env_script" "$runtime"
export PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
cd "$root"
test "$("$PY" -c 'from importlib.metadata import version; print(version("vllm"))')" = 0.19.1
IFS=',' read -r -a cards <<<"$CUDA_VISIBLE_DEVICES"
test "${#cards[@]}" -eq 4
devices="$CUDA_VISIBLE_DEVICES"
nvidia-smi --id="$devices" --query-gpu=index,name,memory.total,memory.used --format=csv,noheader,nounits >"$runtime/GPU_BEFORE.csv"
"$PY" -B -c 'import csv,sys; rows=list(csv.reader(open(sys.argv[1]))); assert len(rows)==4 and all("A800" in r[1] and int(r[2])>=78000 for r in rows)' "$runtime/GPU_BEFORE.csv"
apps() { nvidia-smi --id="$devices" --query-compute-apps=pid --format=csv,noheader,nounits; }
test -z "$(apps)"
pids=()
urls=()
finish() {
    local rc=$? pid i alive
    trap - EXIT TERM INT
    for pid in "${pids[@]}"; do kill -TERM -- "-$pid" 2>/dev/null || true; done
    for ((i=0;i<20;i++)); do
        alive=0
        for pid in "${pids[@]}"; do if kill -0 -- "-$pid" 2>/dev/null; then alive=1; fi; done
        if test "$alive" = 0; then break; fi
        sleep 1
    done
    for pid in "${pids[@]}"; do kill -KILL -- "-$pid" 2>/dev/null || true; done
    for pid in "${pids[@]}"; do wait "$pid" 2>/dev/null || true; done
    for ((i=0;i<45;i++)); do
        if test -z "$(apps)"; then break; fi
        sleep 2
    done
    nvidia-smi --id="$devices" --query-gpu=index,name,memory.total,memory.used --format=csv,noheader,nounits >"$runtime/GPU_AFTER.csv"
    "$PY" -B - "$runtime" "$rc" <<'PY'
import csv,json,os,sys
from pathlib import Path
root=Path(sys.argv[1])
rows=list(csv.reader((root/'GPU_AFTER.csv').read_text().splitlines()))
before=list(csv.reader((root/'GPU_BEFORE.csv').read_text().splitlines()))
assert len(rows)==4 and rows==before,(before, rows)
part=root/'GPU_IDLE_M2IND_SERVICE.json.part'
part.write_text(json.dumps(dict(allocation=os.environ['SLURM_JOB_ID'],step=os.environ.get('SLURM_STEP_ID','batch'),
                              four_idle=True,model_stopped=True,exit_code=int(sys.argv[2]),hardware=rows))+'\n')
part.replace(root/'GPU_IDLE_M2IND_SERVICE.json')
PY
    test -z "$(apps)"
    printf 'QWEN_STEP_EXIT=%s GPU_IDLE=4/4\n' "$rc"
    exit "$rc"
}
trap finish EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
mapfile -t ports < <("$PY" -c 'import socket; ss=[socket.socket() for _ in range(2)]; [s.bind(("127.0.0.1",0)) for s in ss]; [print(s.getsockname()[1]) for s in ss]')
test "${#ports[@]}" -eq 2
for i in 0 1; do
    if [[ "$i" == 1 ]]; then
        mode=mtp
        spec=(--speculative-config '{"method": "qwen3_5_mtp", "num_speculative_tokens": 2}')
    fi
    dir="$runtime/replica-$i"
    mkdir "$dir"
    port="${ports[$i]}"
    cache="$cache_root/$mode/replica-$i"
    mkdir -p "$cache"
    seed="$(dirname "$root")/runtime/replica-$i"
    if test "$mode" = base; then
        for folder in vllm triton inductor; do
            if test -d "$seed/$folder" && test ! -e "$cache/$folder"; then
                cp -a --reflink=auto "$seed/$folder" "$cache/$folder"
            fi
        done
    fi
    cmd=("$PY" -m vllm.entrypoints.openai.api_server --model "$model" --served-model-name Qwen3.8-27B
         --host 127.0.0.1 --port "$port" --tensor-parallel-size 2 --language-model-only
         --enable-prefix-caching --max-model-len 98304 --reasoning-parser qwen3 --reasoning-config '{"reasoning_start_str":"<think>","reasoning_end_str":"</think>\n\n"}'
         --generation-config vllm --gpu-memory-utilization 0.90 --max-cudagraph-capture-size 512 "${spec[@]}")
    printf '%q ' "${cmd[@]}" >"$dir/launch.txt"
    CUDA_VISIBLE_DEVICES="${cards[2*i]},${cards[2*i+1]}" VLLM_CACHE_ROOT="$cache/vllm" TRITON_CACHE_DIR="$cache/triton" \
      TORCHINDUCTOR_CACHE_DIR="$cache/inductor" setsid "${cmd[@]}" >"$dir/server.log" 2>&1 &
    pids+=("$!")
    urls+=("http://127.0.0.1:$port")
done
date -u +'%FT%TZ QWEN_STARTING_98K'; echo "R46_DECODE_MODE=$mode"
for ((i=0;i<360;i++)); do
    ready=0
    for rep in 0 1; do
        kill -0 "${pids[$rep]}"
        if curl -q --noproxy '*' -fsS --max-time 3 "${urls[$rep]}/v1/models" 2>/dev/null |
            "$PY" -c 'import json,sys; assert any(x["id"]=="Qwen3.8-27B" and x["max_model_len"]==98304 for x in json.load(sys.stdin)["data"])' 2>/dev/null; then
            ready=$((ready+1))
        fi
    done
    if test "$ready" = 2; then break; fi
    sleep 5
done
test "$ready" = 2
date -u +'%FT%TZ QWEN_READY_98K'
"$PY" -B "$control/smoke_m2ind.py" "$runtime" "${urls[@]}"
while kill -0 "${pids[0]}" "${pids[1]}" 2>/dev/null; do
    if test -e "$root/STOP_M2IND"; then exit 0; fi

    if test -f "$root/DRAINED_0" && ! test -e "$root/MTP_0";then
        pid="${pids[0]}"
        kill -TERM -- "-$pid" || true
        for k in {1..50}; do if ! kill -0 -- "-$pid" 2>/dev/null; then break;fi;sleep 1;done
        if kill -0 -- "-$pid" 2>/dev/null;then kill -KILL -- "-$pid" || true;fi
        wait "$pid" || true
        i=0
        dir="$runtime/mtp-0"
        mkdir "$dir"
        port="${ports[0]}"
        cache="$cache_root/mtp/replica-0"
        mkdir -p "$cache"
    cmd=("$PY" -m vllm.entrypoints.openai.api_server --model "$model" --served-model-name Qwen3.8-27B
         --host 127.0.0.1 --port "$port" --tensor-parallel-size 2 --language-model-only
         --enable-prefix-caching --max-model-len 98304 --reasoning-parser qwen3 --reasoning-config '{"reasoning_start_str":"<think>","reasoning_end_str":"</think>\n\n"}'
         --generation-config vllm --gpu-memory-utilization 0.90 --max-cudagraph-capture-size 512 "${spec[@]}")
    printf '%q ' "${cmd[@]}" >"$dir/launch.txt"
    CUDA_VISIBLE_DEVICES="${cards[2*i]},${cards[2*i+1]}" VLLM_CACHE_ROOT="$cache/vllm" TRITON_CACHE_DIR="$cache/triton" \
      TORCHINDUCTOR_CACHE_DIR="$cache/inductor" setsid "${cmd[@]}" >"$dir/server.log" 2>&1 &

        pids[0]=$!
        for k in {1..360};do
            kill -0 "${pids[0]}"
            if curl -q --noproxy '*' -fsS --max-time 3 "${urls[0]}/v1/models" 2>/dev/null |
            "$PY" -c 'import json,sys; assert any(x["id"]=="Qwen3.8-27B" and x["max_model_len"]==98304 for x in json.load(sys.stdin)["data"])' 2>/dev/null; then
                touch "$root/MTP_0";break
            fi
            if test -e "$root/STOP_M2IND"; then exit 0;fi
            sleep 3
        done
        test -e "$root/MTP_0"
    fi
    sleep 3
done
exit 1
