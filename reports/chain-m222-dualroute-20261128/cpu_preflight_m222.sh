#!/bin/bash
set -euo pipefail
umask 077
ctl=$1
work=$2
project=$(dirname "$work")
prior="$project/chain-m22-groundtruth-20261128"
base=/file_storage01/home/weiyu/lanyi
py="$base/envs/successful_phase05_20261007/bin/python"
cd "$ctl"
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$ctl/code"
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
sha256sum -c SHA256SUMS
sha256sum -c CODE_SHA256SUMS
sha256sum -c PROMPT_SHA256SUMS
sha256sum -c DELIVERY_SHA256SUMS
(
    cd "$work/audit"
    sha256sum -c SHA256SUMS
)
bash -n "$ctl/serve_m222.sh"
"$py" -B -m unittest discover -s code -p 'test*.py' -v >"$work/TEST_RESULTS.txt" 2>&1
"$py" -B - "$work/audit" <<'PY'
from pathlib import Path
import sys
from m222_design271 import read_cases
assert len(read_cases(Path(sys.argv[1])))==271
PY
"$py" -B code/m22_runner.py preflight --root "$work" --calibration "$prior/calibration" \
    --project "$project" --service "$work/serving/SERVICE.json" --m22 "$prior"
if test -s "$work/SAGE_TEST_IDENTITIES.json"; then
    "$py" -B code/m22_cohort.py "$work/holdout50" "$project" "$work/SAGE_TEST_IDENTITIES.json"
fi
