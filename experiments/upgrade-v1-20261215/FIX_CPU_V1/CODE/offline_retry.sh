#!/bin/bash
set -euo pipefail
# Called only after an authorized run has stopped its dedicated Judge step.
# A failed guard prevents the retry command from being executed.
if [[ $# -lt 4 ]]; then
  printf '%s\n' 'Usage: offline_retry.sh JOB.STEP IDLE_CSV RELEASE_JSON CMD [ARGS...]' >&2
  exit 64
fi
step=$1
baseline=$2
receipt=$3
shift 3
python3 "$(dirname "$0")/judge_release.py" "$step" "$baseline" "$receipt"
exec "$@"
