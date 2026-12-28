set -euo pipefail
cd "$D"
bash CODE/check.sh
"$V/bin/python" -B CODE/verify.py
"$V/bin/python" -B CODE/summarize.py
"$V/bin/python" -B CODE/seal.py
cd "$D-public"
"$V/bin/python" -B "$D/CODE/publish.py"
bash commit.sh
