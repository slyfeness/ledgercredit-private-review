#!/bin/bash
#SBATCH -p gre
#SBATCH -A professors
#SBATCH -c 4
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --mem=18G
#SBATCH -t 00:15:00
set -eu
umask 077
: "${SLURM_JOB_ID:?CPU allocation required}" "${w:?scratch root}" "${u:?pinned source directory}" "${b:?storage root}" "${PY:?python path}"
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/CODE" OMP_NUM_THREADS=2
export TRANSFORMERS_OFFLINE=1
export XDG_CACHE_HOME="$w/cache" TMPDIR="$w/tmp"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
"$PY" CODE/integrate.py
"$PY" -u -m unittest discover -s CODE -v
"$PY" CODE/audit.py
