source env.sh
test "$SLURM_JOB_ID" = 246580
test -f SCREEN.ok
test -s judge_inputs.json
test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)"
export PYTHONPATH="$Z" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 VLLM_NO_USAGE_STATS=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
IFS=, read -ra cards <<<"$CUDA_VISIBLE_DEVICES"
export loc=$(mktemp -d /tmp/musique.grpo.XXXXXXXX)
export VLLM_RPC_BASE_PATH="$loc" TMPDIR="$loc" TMP="$loc" TEMP="$loc"
export TRITON_CACHE_DIR="$loc/triton" TORCHINDUCTOR_CACHE_DIR="$loc/inductor" VLLM_CACHE_ROOT="$loc/vllm"
judge(){
 local tag=$1 gpu=$2 model=$3 tp=$4 frac=$5 port=$6
 mkdir -p "$tag"
 export BENCH_CONTROL="$Z/$tag" CUDA_VISIBLE_DEVICES="$gpu"
 exec "$b/envs/successful_phase05_20261007/bin/python" -m vllm.entrypoints.openai.api_server --model "$model" --served-model-name "$tag" --host 127.0.0.1 --port "$port" --tensor-parallel-size "$tp" --language-model-only --max-model-len 16384 --generation-config vllm --gpu-memory-utilization "$frac" --max-num-seqs 64 --enforce-eager --enable-sleep-mode --middleware judge_sleep9.monitor
}
test "${#cards[@]}" = 4
judge judge27a "${cards[0]},${cards[1]}" "$b/models/Qwen3.8-27B" 2 0.61 49381 >logs/judge27a.$SLURM_STEP_ID.log 2>&1 &
pid_a=$!
judge judge27b "${cards[2]},${cards[3]}" "$b/models/Qwen3.8-27B" 2 0.61 49382 >logs/judge27b.$SLURM_STEP_ID.log 2>&1 &
pid_b=$!
trap 'kill "$pid_a" "$pid_b" 2>/dev/null || true;wait "$pid_a" || true;wait "$pid_b" || true' EXIT
python3 -u - "$pid_a" "$pid_b" <<'PY'
import sys,time,os
from judges import api
for name,pid in zip(['judge27a','judge27b'],sys.argv[1:]):
 for n in range(600):
  os.kill(int(pid),0)
  try:
   api(name);break
  except Exception:time.sleep(2)
 else:raise RuntimeError(name)
 print(name,'ready')
PY
"$py" -u replay.py
