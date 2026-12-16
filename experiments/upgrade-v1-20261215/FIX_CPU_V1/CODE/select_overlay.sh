#!/bin/bash
# Source after setting up the chosen isolated environment.
: "${FIX_ROOT:?Set FIX_ROOT to the CPU fix directory}"
case "${1:-}" in
  cw) repo=CW-GRPO ;;
  gi) repo=verl-agent ;;
  *) printf '%s\n' 'Usage: source select_overlay.sh cw|gi' >&2; return 64 ;;
esac
if [[ ! -f "$FIX_ROOT/work/$repo/verl/__init__.py" ]]; then
  printf 'Missing verified rollout overlay: %s\n' "$FIX_ROOT/work/$repo" >&2
  return 66
fi
export PYTHONPATH="$FIX_ROOT/work/$repo${PYTHONPATH:+:$PYTHONPATH}"
unset repo
