#!/bin/bash
set -euo pipefail
umask 077
cd "$1"
tar xf staged.tar
export PYTHONUNBUFFERED=1
py=/file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python
bash serve_m2full.sh "$PWD" mtp "$SLURM_JOB_ID" >SERVICE_M2FULL.log 2>&1 &
server=$!
finish() {
    rc=$?
    trap - EXIT
    touch STOP_M2FULL
    wait "$server" || rc=1
    printf '%s\n' "$rc" > BATCH_EXIT
    if test "${CANCEL_OWN_JOB:-0}" = 1; then scancel "$SLURM_JOB_ID"; fi
    exit "$rc"
}
trap finish EXIT
trap 'exit 143' TERM
"$py" -B run_m2full.py >RUN.log 2>&1 &
driver=$!
while kill -0 "$driver" 2>/dev/null; do
    if ! kill -0 "$server" 2>/dev/null; then kill -TERM "$driver" 2>/dev/null || true; wait "$driver" || true; exit 1; fi
    sleep 3
done
wait "$driver"
