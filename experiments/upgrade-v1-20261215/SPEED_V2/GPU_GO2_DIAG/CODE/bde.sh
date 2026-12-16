#!/bin/bash
set -euo pipefail
source "$z/code/job.sh" "$1"
if [[ "$1" == B ]]; then
  invoke B
  echo B_OK
elif [[ "$1" == DE || "$1" == D ]]; then
  export GO2_CASE=$z/cases/DE
  mkdir -p "$GO2_CASE"
  export TMPDIR="$z/tmp" HF_HOME="$w/cache" XDG_CACHE_HOME="$w/cache"
  function hf {
     local tag=$1 device=$2 localdir
     source "$d/ENV/activate.sh" cw
     localdir=$(mktemp -d /tmp/lcd.XXXXXXXX)
     export CUDA_VISIBLE_DEVICES="$device" TMPDIR="$localdir" TRITON_CACHE_DIR="$localdir/triton" TORCHINDUCTOR_CACHE_DIR="$localdir/inductor"
     export PYTHONPATH="$z/code:$PYTHONPATH"
     "$X" -u code/score_hf.py "$tag"
  }
  if [[ "$1" == D ]]; then
     hf D "${values[0]}" > "$GO2_CASE/D-$SLURM_STEP_ID.log" 2>&1
     echo D_OK
     exit 0
  fi
  hf D "${values[0]}" > "$GO2_CASE/D-$SLURM_STEP_ID.log" 2>&1 & dp=$!
  hf E "${values[1]}" > "$GO2_CASE/E-$SLURM_STEP_ID.log" 2>&1 & ep=$!
  dr=0; er=0
  wait "$dp" || dr=$?
  wait "$ep" || er=$?
  test "$dr" = 0 && test "$er" = 0 || exit 1
  echo DE_OK
fi
