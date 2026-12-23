source env.sh
bash judge.sh
sha256sum -c REPLAY.sha256
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,memory.used --format=csv
