#!/bin/bash
source env.sh
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,memory.used --format=csv
export PORT=18651 TOPK=3 DIRECT_IO=1
bash runner.sh test
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,memory.used --format=csv
"$ep" -u report.py
