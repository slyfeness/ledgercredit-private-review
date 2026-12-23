source env.sh
test ! -e APPROVED.sha256
export CUDA_VISIBLE_DEVICES=''
bash config_wr_check.sh
"$py" -m py_compile approval_manifest.py credit_startup.py production_status.py
"$py" disk_wr.py
"$py" approval_manifest.py --candidate
test ! -e APPROVED.sha256
touch CONFIGURED
