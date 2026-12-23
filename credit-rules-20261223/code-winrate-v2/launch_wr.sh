#!/bin/bash
set -euo pipefail
umask 077
export W=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
export b=/file_storage01/home/weiyu/lanyi
export L="$b/projects/ledger-grpo-pilot"
export p=/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot
export w="$L/upgrade-v1-20261215"
export G="$w/gpu-go2-fix2" E="$L/WIKI23-E5-01" S="$L/IS-FILTER-01"
export BASE="$L/GRPO-IS4B-100" M="$L/grpo-musique4b-20261217"
export OUTCOME="$L/outcome-judge-is-v1" CH="$p/control/resident-4gpu-pool-20261129/with_four_gpus.sh"
export py="$b/envs/successful_phase05_20261007/bin/python"
export BASE_RUN="$BASE/run-060-restart"
export GRPO_CONTINUATION="$BASE/run-resume-40-20261223T022158"
export GRPO_CONTINUATION_STEP=246580.213
export PRE="$L/GRPO-IS4B-PRE"
if [[ "$(printenv WR_QUEUE_MODE || true)" == "" && "$#" -gt 0 && "$1" == --manual ]];then
 export WR_QUEUE_MODE=manual
 shift
fi
if [[ "$#" -gt 0 && "$1" == --detach ]];then
 shift
 test -s "$W/APPROVED.sha256" || { echo "APPROVAL_REQUIRED" >&2;exit 2; }
 exec nohup setsid --fork bash "$W/wr_queue.sh" "$@" </dev/null >>"$W/queue.log" 2>&1
fi
exec bash "$W/wr_queue.sh" "$@"
