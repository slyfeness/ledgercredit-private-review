#!/bin/bash
source env.sh
export CUDA_VISIBLE_DEVICES='' WR_BUFFER_STEPS=13 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH"
"$X" -u prepare_wr.py
bash test_a.sh
"$X" -m py_compile verl/trainer/ppo/ray_trainer.py verl/workers/actor/dp_actor.py observe.py configure.py credit_startup.py v4_text.py test_v4.py
"$X" -u test_startup.py
"$X" -u test_buffer.py
"$X" -u test_v4.py
