source env.sh
export CUDA_VISIBLE_DEVICES=''
"$py" - <<'PY'
from pathlib import Path
import ast
for name in ['production_status.py','observe.py','configure.py','judges.py','train_audit.py']:
 ast.parse(Path(name).read_bytes(),filename=name)
assert Path('train.parquet').is_file() and Path('val.parquet').is_file()
assert 'def after_initial_validation' in Path('observe.py').read_text()
assert 'production_status.milestone' in Path('observe.py').read_text()
print('Training controller and reporting hooks verified')
PY
