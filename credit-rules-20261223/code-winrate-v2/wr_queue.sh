#!/bin/bash
set -Eeuo pipefail
umask 077
controller_pid=$$
controller_host=$(hostname)
completed=0
alert_written=0
status(){
 printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" |tee -a "$W/control.log"
}
notice(){
 printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" > "$W/ALERT"
 status "$*"
}
alert(){
 notice "$*"
 alert_written=1
}
heartbeat(){
 local phase=$1
 printf '%s pid=%s host=%s phase=%s\n' "$(date -u +%FT%TZ)" "$controller_pid" "$controller_host" "$phase" > "$W/QUEUE_HEARTBEAT.$controller_pid"
 mv -f "$W/QUEUE_HEARTBEAT.$controller_pid" "$W/QUEUE_HEARTBEAT"
}
have_receipts(){
 test -s "$1/TRAIN_DONE" && test -s "$1/END_UTC"
}
wait_for_receipts(){
 local directory=$1 phase=$2 deadline=$((SECONDS+300)) remaining
 while true;do
  heartbeat "$phase"
  # Refresh the directory listing before probing the two receipts.
  ls -f -- "$directory" >/dev/null 2>&1 || true
  if have_receipts "$directory";then return 0;fi
  remaining=$((deadline-SECONDS))
  if ((remaining<=0));then return 1;fi
  sleep "$((remaining<10 ? remaining : 10))"
 done
}
on_exit(){
 local rc=$1 line=$2
 trap - EXIT ERR
 if test "$completed" = 0 && test "$alert_written" = 0;then
  alert "QUEUE_UNEXPECTED_EXIT line=$line exit=$rc pid=$controller_pid" || true
 fi
 if test "$lock_held" = 1;then
  heartbeat "exit-$rc" || true
 fi
}
lock_held=0
trap 'queue_error_line=$LINENO' ERR
trap 'on_exit "$?" "${queue_error_line:-$LINENO}"' EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
cd "$W"
exec 8>"$W/queue.lock"
flock -n 8 || { alert "QUEUE_ALREADY_RUNNING exit=75";exit 75; }
lock_held=1
parent_pid=$(ps -o ppid= -p "$controller_pid" | tr -d '[:space:]')
status "QUEUE_STARTED pid=$controller_pid ppid=$parent_pid host=$controller_host"
heartbeat starting
test -s APPROVED.sha256 || { alert "APPROVAL_REQUIRED";exit 2; }
mode=$(printenv WR_QUEUE_MODE || echo wait)
resume=
if test "$#" -gt 0;then
 test "$#" -eq 2 && test "$1" = --resume
 resume=$(readlink -f "$2")
 [[ "$resume" == "$W"/run-*/global_step_* ]]
 test -s "$resume/RESUME_READY.json"
 mode=manual
fi
baseline=$(readlink -f "${GRPO_CONTINUATION:-$BASE_RUN}")
if [[ -n "${GRPO_CONTINUATION:-}" ]];then
 test "$(cat "$baseline/STEP")" = "$GRPO_CONTINUATION_STEP" || { alert "RESUMED_STEP_CHANGED";exit 1; }
fi
test "$baseline" = "$(cat "$BASE/ACTIVE")" || { alert "BASELINE_PATH_CHANGED";exit 1; }
unknown_since=-1
unknown_warned=0
while ! have_receipts "$baseline";do
 heartbeat waiting-baseline
 if test "$mode" = manual;then alert "BASELINE_NOT_DONE";exit 1;fi
 state=UNKNOWN
 baseline_step=missing
 if test -s "$baseline/STEP";then baseline_step=$(cat "$baseline/STEP");fi
 if test "$baseline_step" != missing && state_output=$(timeout 15s sacct -j "$baseline_step" -n -P -o State 2>>"$W/queue-sacct.log");then
  state=${state_output%%$'\n'*}
  state=${state%% *}
  state=${state:-UNKNOWN}
 fi
 if test "$state" = UNKNOWN;then
  if test "$unknown_since" = -1;then unknown_since=$SECONDS;fi
  if test "$unknown_warned" = 0 && (( SECONDS - unknown_since >= 1800 ));then
   notice "BASELINE_ACCOUNTING_UNKNOWN_30M $baseline_step; still waiting"
   unknown_warned=1
  fi
 else
  unknown_since=-1
  unknown_warned=0
 fi
 case "$state" in
  FAILED*|CANCELLED*|TIMEOUT*|OUT_OF_MEMORY*|COMPLETED*|NODE_FAIL*|BOOT_FAIL*|PREEMPTED*|DEADLINE*|REVOKED*)
   if ! have_receipts "$baseline";then
    status "WAITING_FOR_BASELINE_RECEIPTS $baseline_step $state"
    if ! wait_for_receipts "$baseline" waiting-baseline-receipts;then
     alert "BASELINE_STOPPED_WITHOUT_COMPLETE_RECEIPTS $baseline_step $state";exit 1
    fi
   fi
   break;;
 esac
 sleep 20
done
test "$(cat "$baseline/TRAIN_DONE")" = 100 || { alert "BASELINE_DID_NOT_COMPLETE_100_STEPS";exit 1; }
test "$baseline" = "$(cat "$BASE/ACTIVE")" || { alert "BASELINE_PATH_CHANGED";exit 1; }
export GRPO_COMPARE_RUN="$BASE_RUN"
busy_since=-1
busy_warned=0
for retry in 0 1;do
 while true;do
  stamp=$(date -u +%Y%m%dT%H%M%S.%NZ)
  attempt="$W/run-$stamp-$retry"
  printf '%s\n' "$attempt" > ACTIVE
  heartbeat requesting-workload
  status "STARTING_WR $attempt"
  rc=0
  srun --jobid=246580 --overlap -N1 -n1 -c24 --gres=gpu:4 --chdir="$W" \
      bash "$CH" bash wr_attempt.sh "$attempt" "$resume" 8>&- || rc=$?
  if test "$rc" != 75 || test -e "$attempt/UPDATE_STARTED";then break;fi
  if test "$mode" = manual;then alert "WORKLOAD_BUSY";exit 75;fi
  if test "$busy_since" = -1;then
   busy_since=$SECONDS
   status "WAITING_FOR_WORKLOAD_LOCK"
  fi
  heartbeat waiting-free-cards
  if test "$busy_warned" = 0 && (( SECONDS - busy_since >= 1800 ));then
   notice "FREE_CARDS_UNAVAILABLE_30M; still waiting"
   busy_warned=1
  fi
  sleep 20
 done
 if test "$rc" = 0;then
  if ! have_receipts "$attempt";then
   status "WAITING_FOR_WR_END_RECEIPTS $attempt"
   if ! wait_for_receipts "$attempt" waiting-wr-end-receipts;then
    alert "MISSING_WR_END_RECEIPTS $attempt";exit 1
   fi
  fi
  status "COMPLETED $attempt"
  completed=1
  exit 0
 fi
 if test -e "$attempt/UPDATE_STARTED" || test "$retry" = 1;then
  alert "TRAINING_STOPPED exit=$rc logs=$attempt/train.raw"
  exit "$rc"
 fi
 busy_since=-1
 busy_warned=0
 status "RETRYING_PREUPDATE_FAILURE exit=$rc logs=$attempt/train.raw"
done
