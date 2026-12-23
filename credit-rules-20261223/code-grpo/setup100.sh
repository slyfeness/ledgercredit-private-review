source env.sh
export CUDA_VISIBLE_DEVICES=''
"$py" -u prep100.py
"$py" -m py_compile observe.py judges.py configure.py
(
 cd "$OUTCOME"
 sha256sum -c SHA256SUMS
)
touch CONFIGURED
