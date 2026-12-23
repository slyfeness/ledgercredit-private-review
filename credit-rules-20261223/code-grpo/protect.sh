source env.sh
export CUDA_VISIBLE_DEVICES='' j="$G" g="$src/verl-agent" base="$L/baselines-v1-rl-only-20261215" P="$W"
cp "$M/HASHES.json" PROTECTED.json
"$py" check_live.py
