set -euo pipefail
cd "$z/RESULT"
py="$b/envs/successful_phase05_20261007/bin/python"
export PYTHONDONTWRITEBYTECODE=1
export TOKENIZERS_PARALLELISM=false
$py ../cost.py
$py ../check.py
$py ../diag_m2.py
$py ../length.py
$py ../timing.py
$py ../build40.py
$py ../pack.py
