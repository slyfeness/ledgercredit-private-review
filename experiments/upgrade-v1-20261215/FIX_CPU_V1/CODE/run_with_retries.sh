#!/bin/bash
set -euo pipefail
if [[ $# -lt 3 ]]; then
  printf '%s\n' 'Usage: bash run_with_retries.sh LOG_PREFIX REPAIR_PROGRAM CMD [ARGS...]' >&2
  exit 64
fi
prefix=$1
repair=$2
shift 2
policy="$(dirname "$0")/retry_policy.py"
for retries in 0 1 2 3; do
  log="$prefix.attempt-$retries.log"
  if "$@" >"$log" 2>&1; then
    exit 0
  else
    status=$?
  fi
  decision=$(python3 "$policy" "$log" "$retries") || exit "$status"
  printf '%s %s\n' "$decision" "$log"
  [[ "$decision" == retry_after_environment_repair ]] || exit "$status"
  "$repair" "$log" || exit "$status"
done
exit 70
