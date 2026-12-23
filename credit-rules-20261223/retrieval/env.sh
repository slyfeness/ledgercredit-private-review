set -euo pipefail
umask 077
export Q=$b/data/searchr1_wiki18_e5 R=$G/work/CW-GRPO/examples/sglang_multiturn/search_r1_like/local_dense_retriever F=$L/FRAMES-TFDS-20230601-RETRIEVAL E=$L/WIKI23-E5-01
cd "$E"
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$E/tmp" HF_HOME="$E/cache" HF_HUB_OFFLINE=1 CUDA_CACHE_PATH="$E/cache/cuda" XDG_CACHE_HOME="$E/cache" TRANSFORMERS_OFFLINE=1 HF_DATASETS_OFFLINE=1 TOKENIZERS_PARALLELISM=true RAYON_NUM_THREADS=4 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export ep="$b/envs/retrieval_e5_20261211/bin/python"
