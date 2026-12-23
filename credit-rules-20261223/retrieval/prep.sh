source env.sh
export CUDA_VISIBLE_DEVICES="" RAYON_NUM_THREADS=2
nice -n 15 "$ep" -u prep.py
