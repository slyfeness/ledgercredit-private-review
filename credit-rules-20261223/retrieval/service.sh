#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$(readlink -f "$0")")"
export b=/file_storage01/home/weiyu/lanyi
export L="$b/projects/ledger-grpo-pilot"
export G="$L/upgrade-v1-20261215/gpu-go2-fix2" W="$L/DS-CMP-01-20261222"
source env.sh
test "$SLURM_JOB_ID" = 246580
test -s acceptance.json
export CUDA_DEVICE_ORDER=PCI_BUS_ID
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
exec "$ep" -u serve.py
