#!/bin/bash
source env.sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 WR_BUFFER_STEPS=13
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH" OUTCOME
"$X" -u prepare_wr.py
archive="$W/replay/window4-baseline"
if test ! -e "$archive";then
 mkdir "$archive"
 mv "$W"/replay/credits-*.jsonl "$W"/replay/fit-*.json "$W"/replay/metrics-*.json "$archive/"
 cp "$W/A_CPU.json" "$archive/A_CPU.json"
fi
"$X" -u test_wr.py
"$X" -u test_buffer.py
bash c_manifest.sh
