source env.sh
export CUDA_VISIBLE_DEVICES=''
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH"
"$X" - <<'PY'
import ast
from pathlib import Path
import dualmem, torch
assert Path(dualmem.__file__).resolve() == Path("dualmem.py").resolve()
for file in ("dualmem.py","configure.py","checkpoint_smoke.py","verl/trainer/main_ppo.py"):
 ast.parse(Path(file).read_bytes(),filename=file)
print("Worker PYTHONPATH resolves",dualmem.__file__,torch.__version__)
PY
