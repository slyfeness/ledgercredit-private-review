source env.sh
export OPEnMP_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
"$py" patch_wr.py
exec nice -n12 "$py" -u prepare_wr.py
