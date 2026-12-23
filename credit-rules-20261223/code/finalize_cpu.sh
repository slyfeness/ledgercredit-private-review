set -euo pipefail
bash test_c.sh
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH" CUDA_VISIBLE_DEVICES=""
"$X" test_startup.py
bash c_manifest.sh
