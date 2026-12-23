#!/bin/bash
set -euo pipefail
umask 077
: "${j:?}" "${w:?}" "${b:?}" "${z:?}"
cd "$j"
root="$j"
end() {
  status=$?
  python3 -S -c 'import json,sys; print(json.dumps({"code":int(sys.argv[1])}))' "$status" >"$root/logs/FOLLOW_DONE.json"
}
trap end EXIT
# The default controller owns the shared GPU lock until it finishes; this observer uses CPU only.
until test -s logs/TERMINAL.json; do sleep 20; done
python3 -S - <<'PY'
import json
from pathlib import Path
x=json.loads(Path("logs/TERMINAL.json").read_text())
assert x["reason"]=="complete",x["reason"]
PY
for i in 1 2 3 4 5; do
  current="$(squeue -h --steps -j227951 -o '%i')"
  if [[ "$current" == '227951.batch' ]]; then break; fi
  sleep 4
done
test "$current" = '227951.batch'
printf '%s\n' 'Default controller and owned GPU steps finished.'
mapfile -t recover < <(python3 -S - <<'PY'
from pathlib import Path
import json
for n in ("CW-GRPO-base-4B","CW-GRPO-base-9B","GiGPO-4B","GiGPO-9B"):
    prior=sorted((Path("cases")/n).glob("attempt-*/STATUS.json"))
    if not prior or len(prior)>=4:
        continue
    if json.loads(prior[-1].read_text())["status"]=="memory_environment":
        print(n)
PY
)
if (( ${#recover[@]} )); then
    cp logs/TERMINAL.json logs/DEFAULT_TERMINAL.json
    cp logs/retrieve-gpu-speed.raw logs/default-gpu-retrieval.raw
    GO2_RETRIEVAL_DEVICE=cpu python3 -u -S code/resume.py "${recover[@]}" >logs/retry-controller.raw 2>&1
fi
srun --jobid=227951 --overlap --exact --gres=none -N1 -n1 -c4 bash -s <<'FAST_CPU'
set -euo pipefail
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1
python3 -S code/fast_runtime_add.py
python3 -S - <<'PY'
from pathlib import Path
for path in Path("code").glob("*.py"):
    compile(path.read_text(),str(path),"exec")
print("Fast runtime source guards passed")
PY
FAST_CPU
python3 -u -S code/fast_driver_add.py >logs/fast-add-controller.raw 2>&1
