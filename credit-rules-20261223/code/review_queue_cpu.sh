#!/bin/bash
source env.sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
bash test_queue_waits.sh
bash review_launch_cpu.sh
