#!/bin/bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
umask 077
: "$SLURM_STEP_ID"
mode=$1;shift
export PORT="$(printenv PORT || echo 8000)" TOPK="$(printenv TOPK || echo 3)"
export WIKI23_URL="http://127.0.0.1:$PORT/retrieve"
export WIKI23_WAIT="$(pwd)/wait_ready.sh"
python3 -c 'import socket,os; s=socket.socket(); s.bind(("127.0.0.1",int(os.environ["PORT"]))); s.close()'
t0=$(date +%s.%N)
bash service.sh &
server=$!
client=
cleanup(){
 if [[ -n "$client" ]]; then kill -TERM "$client" 2>/dev/null || true; wait "$client" || true;fi
 kill -TERM "$server" 2>/dev/null || true;wait "$server" || true
}
trap cleanup EXIT
if [[ "$mode" = paired ]];then
 "$@" &
 client=$!
fi
python3 -u probe.py "$t0" "$server" "$mode"
if [[ "$mode" = paired ]];then wait "$client";client=
elif [[ "$mode" = serve ]];then wait "$server"
else test "$mode" = test;fi
