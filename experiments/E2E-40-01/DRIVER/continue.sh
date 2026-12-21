set -euo pipefail
umask 077
cd "$z/RESULT"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
py=$b/envs/successful_phase05_20261007/bin/python
$py ../hardware.py &
watcher=$!
trap 'rc=$?; kill "$watcher" 2>/dev/null || true;wait "$watcher" || true;echo EXIT=$rc $(date -Is)' EXIT
date -Is
test -s idle-needs.json
test -s U6T/STATS.json
test ! -e COST/m2.json
bash "$PWD/ledgercredit/m2_start.sh" "$PWD" base m2
date -Is
$py ../after_m2.py
bash "$PWD/ledgercredit/service.sh" "$PWD" mtp m3
$py ledgercredit map
date -Is
echo MAPPED
