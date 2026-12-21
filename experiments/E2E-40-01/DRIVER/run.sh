set -euo pipefail
umask 077
cd "$z/RESULT"
until grep -q '^EXIT=' "$e/go.log"; do sleep 5;done
grep -q '^EXIT=0 ' "$e/go.log" || exit 42
test -s "$e/data/idle-mtp.json"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
py=$b/envs/successful_phase05_20261007/bin/python
$py ../estimate.py
$py - <<'PY'
import json,pathlib,os
r=lambda x : json.loads(pathlib.Path(x).read_bytes())
assert r(pathlib.Path(os.environ['e'])/'data/idle-mtp.json')['four_idle']
d=r('SCHEDULE_ESTIMATE.json')['recorded']
print('BATCH ESTIMATED',d['batch']['median'],'ELASTIC',d['elastic']['median'])
assert d['elastic']['median']>=.9*d['batch']['median']
assert not pathlib.Path('U6T').exists()
assert not pathlib.Path('RAW').exists()
assert len(r('LOCATIONS.json'))==37
PY
$py ../hardware.py &
watcher=$!
trap 'rc=$?; kill "$watcher" 2>/dev/null || true;wait "$watcher" || true;echo EXIT=$rc $(date -Is)' EXIT
date -Is
if ! test -e U6T/STATS.json;then bash "$PWD/ledgercredit/u6_service.sh" "$PWD" mtp needs; fi
date -Is
$py ../bridge.py m2
date -Is
bash "$PWD/ledgercredit/service.sh" "$PWD" base m2
date -Is
$py ../bridge.py m3
bash "$PWD/ledgercredit/service.sh" "$PWD" mtp m3
$py ledgercredit map
date -Is
echo MAPPED
