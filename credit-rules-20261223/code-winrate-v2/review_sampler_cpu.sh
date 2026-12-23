#!/bin/bash
source env.sh
test ! -e APPROVED.sha256
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
bash config_wr_check.sh
source "$w/deliver/ENV/activate.sh" cw
local_tmp=$(mktemp -d /tmp/wr-sampler.XXXXXX)
export TMPDIR="$local_tmp" TMP="$local_tmp" TEMP="$local_tmp"
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH"
"$X" -u test_sampler_order.py
