#!/bin/bash
source env.sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
"$py" -u test_launch_deep.py "$@"
bash c_manifest.sh
