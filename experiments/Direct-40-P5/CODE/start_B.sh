set -euo pipefail
cd "$D"
exec "$V/bin/python" -Bu CODE/stage_b.py > B/VERIFY/run.log
