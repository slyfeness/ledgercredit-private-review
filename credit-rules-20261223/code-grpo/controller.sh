#!/bin/bash
set -euo pipefail
umask 077
cd "$W"
exec 8>"$W/control.lock"
flock -n 8 || exit 75
state(){
 printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" |tee -a control.log
}
launch(){
 local dir=$1 fraction=$2 resume=$3
 printf '%s\n' "$dir" > ACTIVE
 state "STARTING $dir gpu_memory_utilization=$fraction"
 srun --jobid=246580 --overlap --nodes=1 --ntasks=1 --cpus-per-task=24 --gres=gpu:4 --chdir="$W" \
   bash "$CH" bash train_attempt.sh "$dir" "$fraction" "$resume" 8>&-
}
if test "$#" -gt 0;then
 test "$#" = 2 && test "$1" = --resume
 checkpoint=$(readlink -f "$2")
 [[ "$checkpoint" == "$W"/run-*/global_step_* ]]
 test -s "$checkpoint/RESUME_READY.json"
 step=$(basename "$checkpoint"|cut -d_ -f3)
 test "$step" -lt 100
 attempt=$(dirname "$checkpoint")
 fraction=$(sed -nE 's/^    gpu_memory_utilization: ([0-9.]+)$/\1/p' "$attempt/RESOLVED_CONFIG.yaml"|head -1)
 test "$fraction" = 0.6 || test "$fraction" = 0.3
 launch "$W/run-resume-$step-$(date -u +%Y%m%dT%H%M%S)" "$fraction" "$checkpoint"
 exit
fi
test -f CONFIGURED
test -f OFFLINE_READY
test -s "$PRE/run/validation.jsonl"
grep -q "^AUDIT_OK " "$W/logs/dry_reward.run"
state "OFFLINE_WIRING_VERIFIED_PRE_VALIDATION_BASELINE"
if launch "$W/run-060" 0.60 "";then state "COMPLETED";exit 0;fi
if test -f STARTED.json || test -s "$W/run-060/metrics.jsonl";then
 state "STOP_AFTER_TRAINING_STARTED"
 exit 1
fi
if test -f "$W/run-060/FALLBACK_BEFORE_UPDATE" || grep -qiE 'CUDA out of memory|OutOfMemoryError|no memory available' "$W/run-060/train.raw";then
 state "RESTARTING_BEFORE_FIRST_UPDATE_AT_0.30"
 if launch "$W/run-030" 0.30 "";then state "COMPLETED";exit 0;fi
fi
state "STOP_INSPECT_LOGS"
exit 1
