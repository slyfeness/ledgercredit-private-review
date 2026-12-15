#!/bin/bash
#SBATCH -p gre
#SBATCH -A professors
#SBATCH -c 4
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --mem=18G
#SBATCH -t 00:30:00
set -euo pipefail
umask 077
: "${SLURM_JOB_ID:?CPU allocation required}" "${w:?new scratch directory}" "${u:?pinned sources}" "${b:?storage root}" "${PY:?python path}"
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/CODE" OMP_NUM_THREADS=2
export TRANSFORMERS_OFFLINE=1
export XDG_CACHE_HOME="$w/cache" TMPDIR="$w/tmp"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" RL_ONLY
"$PY" - <<'PY'
import json
from pathlib import Path
cfg=json.loads(Path('CONFIG.example.json').read_text())
assert cfg['model']=={'path':'/placeholder/policy','chat_template':None}
assert cfg['data']['input']=='FIXTURES/questions.jsonl' and not cfg['eg']['claims_file']
assert not Path('FIXTURES/questions.jsonl').is_symlink()
assert len(Path('FIXTURES/questions.jsonl').read_text().splitlines())==5
PY
"$PY" -u CODE/check_rl_only.py -v 2>&1 | tee RL_ONLY/tests.txt
"$PY" -u CODE/collect_rl_only.py
"$PY" -u CODE/replay_rl_only.py
