#!/bin/bash
set -euo pipefail
umask 077
b=/file_storage01/home/weiyu/lanyi
export b
w="$b/projects/ledger-grpo-pilot/upgrade-v1-20261215"
root="$w/gpu-go2-fix2"
test "$SLURM_JOB_ID" = 227951
IFS=, read -r -a cards <<<"$CUDA_VISIBLE_DEVICES"
mode="$1"
printf '%s.%s\n' "$SLURM_JOB_ID" "$SLURM_STEP_ID" >"$root/logs/$mode.STEP"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TRANSFORMERS_OFFLINE=1
if [[ "$mode" == retrieve ]]; then
  if [[ "$2" == gpu ]]; then
    export OMP_NUM_THREADS=2
    driver=retrieve_gpu.py
  else
    export CUDA_VISIBLE_DEVICES="${cards[0]}" OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6
    driver=retrieve.py
  fi
  exec "$b/envs/retrieval_e5_20261211/bin/python" -u "$root/code/$driver" \
    "$root/work/CW-GRPO/examples/sglang_multiturn/search_r1_like/local_dense_retriever/retrieval_server.py" \
    "$b/data/searchr1_wiki18_e5"
fi
test "$mode" = judge
/usr/bin/python3 -S -c 'import socket,sys; s=socket.socket(); s.bind(("127.0.0.1",int(sys.argv[1])))' "$2"
export CUDA_VISIBLE_DEVICES="${cards[2]},${cards[3]}" VLLM_NO_USAGE_STATS=1
localdir=/tmp/go2-judge.pgiVwyJb
if ! [[ -d "$localdir" && ! -L "$localdir" && -O "$localdir" && "$(stat -c %a "$localdir")" == 700 ]]; then localdir=$(mktemp -d /tmp/go2-judge.XXXXXXXX); fi
[[ "$(findmnt -nr -o FSTYPE -T "$localdir")" =~ ^(ext4|xfs|btrfs)$ ]]
export TRITON_CACHE_DIR="$localdir/triton" TORCHINDUCTOR_CACHE_DIR="$localdir/inductor"
export VLLM_CACHE_ROOT="$localdir/vllm"
python3 -S - "$w/wiring227951/judge-restored/resident/runtime/replica-1/launch.txt" "$2" <<'PY'
import os,shlex,sys
from pathlib import Path
args=shlex.split(Path(sys.argv[1]).read_text())
assert args[1:3]==["-m","vllm.entrypoints.openai.api_server"]
assert args[args.index("--tensor-parallel-size")+1]=="2"
args[args.index("--port")+1]=sys.argv[2]
if os.getenv("GO2_FAST_PROFILE","").startswith("master-v1/bench/"):
    assert args[args.index("--gpu-memory-utilization")+1]=="0.90"
    args[args.index("--gpu-memory-utilization")+1]="0.78"
    print("TP2 temporary Judge utilization=0.78. GPU Flat reserves 9.05 GiB per card.",flush=True)
    pos=args.index("--reasoning-parser")
    assert args[pos+1]=="qwen3"
    del args[pos:pos+2]
    print("CW/EG temporary Judge D: server reasoning parser disabled",flush=True)
os.execv(args[0],args)
PY
