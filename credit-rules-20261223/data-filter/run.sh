source env.sh
test "$SLURM_JOB_ID" = 246580
test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)"
export PORT=8000 TOPK=3
bash "$E/service.sh" >"logs/e5.$SLURM_STEP_ID" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true;wait "$pid" || true' EXIT
"$py" -u filter.py
echo SCREENED
