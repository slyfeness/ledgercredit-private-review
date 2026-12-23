#!/bin/bash
set -euo pipefail
for ((i=0;i<480;i++));do
 if curl -q --noproxy '*' -fs --max-time 1 "http://127.0.0.1:$PORT/health" |grep -q '"resident":true';then
  exit 0
 fi
 sleep .5
done
echo "retrieval not ready" >&2
exit 1
