source env.sh
export CUDA_VISIBLE_DEVICES=''
"$ep" -u test_cpu.py
"$ep" - <<'PY'
import ast,os
from pathlib import Path
for p in Path('.').glob('*.py'):
 ast.parse(p.read_text())
print('syntax OK')
from live import *
print(faiss.GpuIndexFlatIP.__init__.__doc__[:360])
print('FAISS',faiss.__version__,torch.__version__)
print('layout part',Path('fast/card0.fp16').stat().st_size)
PY
