source env.sh
export CUDA_VISIBLE_DEVICES=''
"$py" verify_replay.py
sha256sum -c REPLAY.sha256
