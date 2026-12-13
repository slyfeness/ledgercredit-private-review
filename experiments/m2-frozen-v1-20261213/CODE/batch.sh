set -euo pipefail
umask 077
test "$SLURM_JOB_ID" = 214928
export PYTHONIOENCODING=utf-8 PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
bash "$M2_CODE/serve_sep.sh" "$PWD" base "$SLURM_JOB_ID" > SERVICE.log 2>&1 &
server=$!
trap 'touch STOP_M2IND; wait "$server"' EXIT
for i in {1..900}; do
    kill -0 "$server"
    if test -f STOP_M2IND; then exit 0; fi
    if test -f runtime/READY_MODELS_M2IND.json && test -f GO; then break; fi
    sleep 2
done
test -f GO
"$M2_BASE/envs/successful_phase05_20261007/bin/python" -B "$M2_CODE/run_r4.py"

