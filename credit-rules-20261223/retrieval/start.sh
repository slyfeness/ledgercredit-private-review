#!/bin/bash
# Run from login shell. Use service.sh directly only within an already locked GPU step.
set -euo pipefail
umask 077
root=$(dirname "$(readlink -f "$0")")
wrapper=/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/resident-4gpu-pool-20261129/with_four_gpus.sh
if [[ $# == 0 ]];then set -- serve;fi
case "$1" in
 test|serve) [[ $# == 1 ]];;
 paired) [[ $# -gt 1 ]];;
 *) echo 'usage: ./start.sh [serve|test|paired MODEL_LAUNCHER ...]' >&2;exit 2;;
esac
exec srun --jobid=246580 --overlap -N1 -n1 -c24 --gres=gpu:4 --chdir="$root" bash "$wrapper" bash "$root/runner.sh" "$@"
