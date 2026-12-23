source env.sh
export CUDA_VISIBLE_DEVICES='' GO2_CASE="$W/tmp/offline-reward" GO2_MODE=speed
mkdir -m700 "$GO2_CASE"
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$PYTHONPATH"
bash protect.sh
"$X" -u dry_reward.py
touch OFFLINE_READY
