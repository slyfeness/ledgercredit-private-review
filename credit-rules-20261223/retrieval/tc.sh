source env.sh
export CUDA_VISIBLE_DEVICES=""
nice -n 15 "$ep" -u test_cpu.py
