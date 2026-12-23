#!/bin/bash
set -euo pipefail
test_root=$(mktemp -d "$W/tmp/queue-fixture-XXXXXX")
export W="$test_root/work" BASE="$test_root/base" BASE_RUN="$test_root/base/old" CH="$test_root/unused"
export WR_QUEUE_MODE=manual
mkdir -p "$W" "$BASE_RUN" "$test_root/bin"
export PATH="$test_root/bin:$PATH"
printf '%s\n' "$BASE_RUN" > "$BASE/ACTIVE"
script=$1
{
cat <<'STUB'
#!/bin/bash
set -eu
args=("$@")
attempt=$(printf '%s\n' "$@"|grep "^$W/run-")
mkdir "$attempt"
case "$TEST_MODE" in
 normal) printf '%s\n' 100 > "$attempt/TRAIN_DONE"; date -u > "$attempt/END_UTC";;
 retry) [[ "$attempt" == *-1 ]] || exit 9
        printf '%s\n' 100 > "$attempt/TRAIN_DONE"; date -u > "$attempt/END_UTC";;
 post) touch "$attempt/UPDATE_STARTED"; exit 9;;
 busy) exit 75;;
 *) exit 100;;
esac
STUB
} > "$test_root/bin/srun"
chmod u+x "$test_root/bin/srun"
must_fail(){
 local expected=$1 actual=0
 bash "$script" || actual=$?
 [[ "$actual" == "$expected" ]]
}
export TEST_MODE=invalid
must_fail 2
grep -q APPROVAL_REQUIRED "$W/ALERT"
printf '%s\n' fixture-only > "$W/APPROVED.sha256"
must_fail 1
grep -q BASELINE_NOT_DONE "$W/ALERT"
echo 100 > "$BASE_RUN/TRAIN_DONE"
date -u > "$BASE_RUN/END_UTC"
TEST_MODE=retry bash "$script"
test "$(grep -c RETRYING_PREUPDATE_FAILURE "$W/control.log")" = 1
export TEST_MODE=post
must_fail 9
test "$(grep -c RETRYING_PREUPDATE_FAILURE "$W/control.log")" = 1
grep -q TRAINING_STOPPED "$W/ALERT"
export TEST_MODE=busy
must_fail 75
grep -q WORKLOAD_BUSY "$W/ALERT"
echo 'CPU queue fixture passed: approval, baseline receipts, retry, stop after marker, busy'
