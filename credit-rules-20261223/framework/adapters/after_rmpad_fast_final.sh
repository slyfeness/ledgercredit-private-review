#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
receipt=logs/RMPAD_FORMAL_EXIT.json
controller=logs/RMPAD_FORMAL_PID
test -s "$controller"
while [[ ! "$receipt" -nt "$controller" ]]; do
    if ! kill -0 "$(cat "$controller")" 2>/dev/null; then
        echo "RMPAD controller exited without a current terminal receipt"
        exit 1
    fi
    sleep 10
done
if ! /usr/bin/python3 -S -c 'import json,sys; sys.exit(json.load(open(sys.argv[1]))["reason"] not in ("complete","complete_with_environment_failures"))' "$receipt"; then
    echo "RMPAD stopped. FAST_FINAL remains unstarted."
    exit 0
fi
lock=/file_storage01/home/weiyu/lanyi/reports/SHARED_GPU_RESIDENT/WORKLOAD_227951.lock
flock -w 15 "$lock" true
exec /usr/bin/python3 -u -S code/fast_final.py
