#!/bin/bash
set -euo pipefail
umask 077
code="$(cd "$(dirname "$0")" && pwd)"
root="$(realpath "$1")"
mode="$2"
cd "$root"
job=$(python3 -c 'import json;print(json.load(open("config.json"))["allocation"])')
test "$SLURM_JOB_ID" = "$job"
export M2_BASE=/file_storage01/home/weiyu/lanyi
export M2_CACHE_ROOT="$M2_BASE/cache/vllm-0.19.1--Qwen3.8-27B-tp2"
tv=(/persist_data/home/weiyu/lanyi/projects/*/third_party/tevatron_phase05/src)
test "${#tv[@]}" = 1
export M2_TEVATRON_SRC="${tv[0]}"
exec 9>"$M2_BASE/reports/SHARED_GPU_RESIDENT/WORKLOAD_$job.lock"
flock -n 9 || exit 76
export PYTHONIOENCODING=utf-8 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
py="$M2_BASE/envs/successful_phase05_20261007/bin/python"
dir="$root/service-$mode-$SLURM_STEP_ID"
mkdir "$dir"
echo "SERVICE $job.$SLURM_STEP_ID $mode"
bash "$code/serve_sep.sh" "$dir" "$mode" "$job" >"$dir/launcher.log" 2>&1 &
server=$!
cleanup() {
    touch "$dir/STOP_M2IND"
    wait "$server" || true
    test -s "$dir/runtime/GPU_IDLE_M2IND_SERVICE.json"
    cp "$dir/runtime/GPU_IDLE_M2IND_SERVICE.json" "$root/idle-$mode.json"
    cat "$dir/runtime/GPU_AFTER.csv"
}
trap cleanup EXIT
for x in {1..900};do
    kill -0 "$server"
    if test -s "$dir/runtime/READY_MODELS_M2IND.json"; then break;fi
    sleep 2
done
test -s "$dir/runtime/READY_MODELS_M2IND.json"
shift 2
"$py" -B ../prepare_m2.py
"$py" -B "$code" "$@" --root "$root" --service "$dir"

