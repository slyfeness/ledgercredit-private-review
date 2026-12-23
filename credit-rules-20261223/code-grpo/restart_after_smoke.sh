#!/bin/bash
set -euo pipefail
umask 077
cd "$W"
exec 8>"$W/control.lock"
flock -n 8 || exit 75
state(){
 printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" |tee -a control.log
}
test -s CHECKPOINT_VERIFIED.json
test -s ckpt-smoke/global_step_1/RESUME_READY.json
test -s run-060/INIT.json
test ! -s run-060/metrics.jsonl
test ! -e run-060/global_step_20
attempt="$W/run-060-restart"
printf '%s\n' "$attempt" > ACTIVE
state "CHECKPOINT_SMOKE_PASSED_RESTART_INITIAL_4B_0.60 $attempt"
if srun --jobid=246580 --overlap -N1 -n1 -c24 --gres=gpu:4 --chdir="$W" \
  bash "$CH" bash train_attempt.sh "$attempt" 0.60 "" 8>&-;then
 state "COMPLETED"
else
 state "STOP_INSPECT_RESTART_LOGS"
 exit 1
fi
