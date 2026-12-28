#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
: "${V:?environment prefix}" "${P:?P1 private root}" "${SLURM_JOB_ID:?use an allocated Slurm step}"
test ! -e BEGIN
mkdir -p CODE COST VERIFY READ REQUESTS PARSED RAW OUTPUTS
date -u +%FT%TZ > BEGIN
bash CODE/source.sh > VERIFY/source.log
"$V/bin/python" -Bu CODE/weights.py > VERIFY/weights.log
"$V/bin/python" -Bu CODE/prepare.py > VERIFY/prepare.log
"$V/bin/python" -Bu CODE/run.py > VERIFY/run.log
"$V/bin/python" -B CODE/finish.py
"$V/bin/python" -B CODE/seal.py
