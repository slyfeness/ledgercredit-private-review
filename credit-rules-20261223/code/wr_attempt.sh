source env.sh
test "$SLURM_JOB_ID" = 246580
[[ -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)" ]] || exit 75
export GRPO_COMPARE_RUN="$BASE_RUN"
"$py" approval_manifest.py --verify
settings=$("$py" launch_settings.py)
while IFS= read -r setting;do export "$setting";done <<<"$settings"
if test -n "$2" && test "$CREDIT_RULE" = winrate;then
    "$py" - "$1" "$2" <<'PYTHON'
import os
from pathlib import Path
import sys
from credit_facts import read
from winrate_credit import FROZEN_SEED,history
target,checkpoint=map(Path,sys.argv[1:])
step=read(checkpoint/"RESUME_READY.json")["step"]
rows,sources=history(step+1,FROZEN_SEED,target,checkpoint.parent,int(os.environ["WR_BUFFER_STEPS"]))
print("Resume fit history verified",len(rows),[s["step"] for s in sources])
PYTHON
fi
exec bash train_attempt.sh "$1" "$GRPO_KV_FRACTION" "$2"
