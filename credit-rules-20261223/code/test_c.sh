source env.sh
export CUDA_VISIBLE_DEVICES=''
source "$w/deliver/ENV/activate.sh" cw
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH" OUTCOME
"$X" -u -c 'from prepare_wr import replay_facts; print("Latest baseline step",replay_facts()); from test_wr import replay; print("Winrate steps",replay())'
"$X" -u test_v4.py
