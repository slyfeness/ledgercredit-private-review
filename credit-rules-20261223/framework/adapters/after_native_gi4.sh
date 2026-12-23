#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
receipt=logs/NATIVE_MEMORY_EXIT_gi4.json
pid=$(cat logs/NATIVE_MEMORY_GI4_PID)
while [[ ! -s "$receipt" ]]; do
    if ! kill -0 "$pid" 2>/dev/null; then
        echo "Native GiGPO 4B controller exited without a receipt"
        exit 1
    fi
    sleep 10
done
check_receipt() {
  /usr/bin/python3 -S -c 'import json,sys; item=json.load(open(sys.argv[1])); assert item["reason"]=="complete" and item["parse"]=="native",item' "$1"
}
check_receipt "$receipt"
sha256sum -c proof/NATIVE_ACTION_SOURCES.sha256
for trial in "cw4 0.30" "cw4-paged 0.30" "cw9 0.50" "gi9 0.50" "gi9-both 0.50"; do
    read -r family ratio <<<"$trial"
    /usr/bin/python3 -u -S code/native_memory.py "$family" "$ratio"
    check_receipt "logs/NATIVE_MEMORY_EXIT_$family.json"
done
date -u +%FT%TZ > logs/NATIVE_MEMORY_AND_GI9_RECOVERY_DONE
