phase=$1
for engine in cw gi; do (
  source "$d/ENV/activate.sh" "$engine"
  export GO2_ROOT="$f/proof/$engine-$phase"
  mkdir -p "$GO2_ROOT/staging"
  "$X" code/check_pad.py "$engine" "$phase"
); done
