source env.sh
export CUDA_VISIBLE_DEVICES=""
nice -n 15 "$ep" -u refilter.py
