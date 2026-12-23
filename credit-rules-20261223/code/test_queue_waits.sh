#!/bin/bash
set -euo pipefail
source env.sh
export QUEUE_TEST=$(mktemp -d "$W/tmp/queue-waits-XXXXXX")
export QUEUE_SCRIPT="$W/wr_queue.sh"
mkdir "$QUEUE_TEST/bin"
export PATH="$QUEUE_TEST/bin:$PATH"
cat > "$QUEUE_TEST/bin/sacct" <<'MOCK'
#!/bin/bash
set -euo pipefail
case "$TEST_CASE" in short-unknown) max=1;; long-unknown|unknown-fatal) max=3;; *) exit 64;; esac
printf '%s\n' query >>"$W/queries"
n=$(wc -l < "$W/queries")
if ((n<=max));then printf 'mock sacct unavailable\n' >&2;exit 1;fi
if test "$max" = 3;then grep -q BASELINE_ACCOUNTING_UNKNOWN_30M "$W/ALERT";fi
test -s "$W/QUEUE_HEARTBEAT"
printf '100\n' > "$BASE_RUN/TRAIN_DONE"
date -u > "$BASE_RUN/END_UTC"
if test "$TEST_CASE" = unknown-fatal;then mkdir "$W/ACTIVE";fi
printf 'COMPLETED\nCOMPLETED\n'
MOCK
cat > "$QUEUE_TEST/bin/srun" <<'MOCK'
#!/bin/bash
set -euo pipefail
printf '%s\n' probe >>"$W/probes"
n=$(wc -l < "$W/probes")
if test "$TEST_CASE" = busy-fatal && test "$n" = 3;then
 mv "$W/ACTIVE" "$W/FIXTURE_ACTIVE"
 mkdir "$W/ACTIVE"
fi
case "$TEST_CASE" in
 long-busy|busy-fatal)
  if ((n<=3));then exit 75;fi
  grep -q FREE_CARDS_UNAVAILABLE_30M "$W/ALERT";;
esac
attempt=$(printf '%s\n' "$@"|awk -v prefix="$W/run-" 'index($0,prefix)==1 {print; exit}')
test -n "$attempt"
mkdir "$attempt"
printf '100\n' > "$attempt/TRAIN_DONE"
case "$TEST_CASE" in
 end-late|end-missing) printf '%s\n' "$attempt" > "$W/receipt-run";;
 *) date -u > "$attempt/END_UTC";;
esac
MOCK
cat > "$QUEUE_TEST/bin/ls" <<'MOCK'
#!/bin/bash
set -euo pipefail
if [[ "$TEST_CASE" == end-* ]];then
  test "$*" = "-f -- $(cat "$W/receipt-run")"
  printf '%s\n' refresh >> "$W/refreshes"
fi
exec /bin/ls "$@"
MOCK
cat > "$QUEUE_TEST/shell-env" <<'MOCK'
if test "$0" = "$QUEUE_SCRIPT";then
 receipt_sleeps=0
 sleep(){
  case "$TEST_CASE" in
   end-late|end-missing)
    test "$1" = 10
    grep -q 'phase=waiting-wr-end-receipts' "$W/QUEUE_HEARTBEAT"
    receipt_sleeps=$((receipt_sleeps+1))
    test "$(wc -l < "$W/refreshes")" = "$receipt_sleeps"
    SECONDS=$((SECONDS+$1))
    if test "$TEST_CASE" = end-late && test "$receipt_sleeps" = 4;then
     date -u > "$(cat "$W/receipt-run")/END_UTC"
    fi;;
   *)
    test "$1" = 20
    grep -Eq 'phase=waiting-(baseline|free-cards)' "$W/QUEUE_HEARTBEAT"
    SECONDS=$((SECONDS+900));;
  esac
  cat "$W/QUEUE_HEARTBEAT" >> "$W/heartbeats"
 }
fi
MOCK
chmod u+x "$QUEUE_TEST/bin/sacct" "$QUEUE_TEST/bin/srun" "$QUEUE_TEST/bin/ls"
export QUEUE_TEST_SHELL="$QUEUE_TEST/shell-env"
run_queue(){ bash -c 'source "$QUEUE_TEST_SHELL"; source "$QUEUE_SCRIPT"' "$QUEUE_SCRIPT" "$@"; }
for TEST_CASE in short-unknown long-unknown long-busy unexpected unknown-fatal busy-fatal end-late end-missing;do
 export TEST_CASE W="$QUEUE_TEST/$TEST_CASE"
 export BASE="$W/baseline" BASE_RUN="$W/baseline/run" CH="$QUEUE_TEST/fake-lock"
 mkdir -p "$BASE_RUN"
 printf '%s\n' "$BASE_RUN" > "$BASE/ACTIVE"
 printf 'fixture-only\n' > "$W/APPROVED.sha256"
 printf '246580.999999\n' > "$BASE_RUN/STEP"
 case "$TEST_CASE" in
  long-busy|busy-fatal|end-late|end-missing)
   printf '100\n' >"$BASE_RUN/TRAIN_DONE"
   date -u >"$BASE_RUN/END_UTC";;
 esac
 rc=0
 if test "$TEST_CASE" = unexpected;then
  run_queue --invalid wrong || rc=$?
 else
  run_queue || rc=$?
 fi
 case "$TEST_CASE" in
  unexpected|unknown-fatal|busy-fatal)
   test "$rc" = 1
   grep -Eq 'QUEUE_UNEXPECTED_EXIT line=[0-9]+ exit=1' "$W/ALERT"
   if test "$TEST_CASE" != unexpected;then grep -Eq '30M.*still waiting' "$W/control.log";fi;;
  end-missing)
   test "$rc" = 1
   grep -q 'MISSING_WR_END_RECEIPTS' "$W/ALERT"
   test "$(wc -l < "$W/heartbeats")" = 30
   test "$(wc -l < "$W/refreshes")" = 31;;
  *)
   test "$rc" = 0
   grep -q phase=exit-0 "$W/QUEUE_HEARTBEAT"
   grep -q 'COMPLETED .*run-' "$W/control.log"
   case "$TEST_CASE" in
    short-unknown)
     test ! -e "$W/ALERT"
     test "$(wc -l < "$W/heartbeats")" = 1;;
    long-unknown|long-busy)
     test "$(wc -l < "$W/heartbeats")" = 3
     test "$(grep -Ec '30M.*still waiting' "$W/control.log")" = 1;;
    end-late)
     test ! -e "$W/ALERT"
     test "$(wc -l < "$W/heartbeats")" = 4
     test "$(wc -l < "$W/refreshes")" = 5;;
   esac;;
 esac
 printf 'Queue fault recovery passed %s\n' "$TEST_CASE"
done
printf '%s\n' "$QUEUE_TEST" > "$(dirname "$QUEUE_SCRIPT")/QUEUE_WAIT_FIXTURE"
