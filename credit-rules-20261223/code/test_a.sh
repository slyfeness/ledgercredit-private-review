source env.sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH" OUTCOME
export GO2_CASE="$W/tmp/integration"
bash protect.sh
"$X" -u test_wr.py
