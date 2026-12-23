#!/bin/bash
set -euo pipefail
umask 077
cd "$j"
exec 9>>"$b/reports/SHARED_GPU_RESIDENT/WORKLOAD_227951.lock"
flock -n 9
test "$(squeue -h -j227951 -o '%i %T %N')" = '227951 RUNNING gpu46'
test "$(squeue --steps -h -j227951 -o '%i')" = '227951.batch'
complete() { code=$?; printf '%s\n' "$code" >logs/RMPAD_PREFLIGHT_EXIT; }
trap complete EXIT
srun --jobid=227951 --overlap --exact --gres=none -N1 -n1 -c4 bash code/rmpad_check.sh cpu >logs/rmpad-now-cpu.raw 2>&1
for phase in rmpad short; do
  date -u +%FT%TZ
  printf '%s\n' "$phase"
  srun --jobid=227951 --overlap --exact --gres=gpu:1 -N1 -n1 -c12 bash code/rmpad_check.sh "$phase" >logs/rmpad-now-"$phase".raw 2>&1
  if [[ "$phase" == rmpad ]]; then
    python3 -S - <<'PY'
import json
from pathlib import Path
d=json.loads(Path("proof/FAST_CHECK_rmpad.json").read_text())
print("D threshold",d["mean"],d["p95"],d["maximum"])
if not d["accepted"]:raise SystemExit(42)
PY
  fi
done
