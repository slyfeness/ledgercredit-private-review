set -euo pipefail
cd "$D"
"$V/bin/python" -B CODE/test_A.py
"$V/bin/python" -Bu CODE/weights.py > VERIFY/weights.log &
verify_pid=$!
"$V/bin/python" -Bu CODE/prepare.py >VERIFY/prepare.log
wait "$verify_pid"
exec "$V/bin/python" -Bu CODE/run.py > VERIFY/run.log
