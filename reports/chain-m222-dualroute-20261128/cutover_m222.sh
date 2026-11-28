#!/bin/bash
set -euo pipefail
umask 077
queued=$1
shared=/file_storage01/home/weiyu/lanyi/reports/SHARED_GPU_RESIDENT
test "$SLURM_JOB_ID" = 203985
exec 9>>"$shared/WORKLOAD_$SLURM_JOB_ID.lock"
flock -n 9
for pass in 1 2; do
    for port in 35223 34003 58405 38875; do
        curl -q --noproxy '*' -fsS --max-time 5 "http://127.0.0.1:$port/metrics" | awk '
            /^vllm:num_requests_running[{ ]/ { run++; running += $NF }
            /^vllm:num_requests_waiting[{ ]/ { wait++; waiting += $NF }
            END { if (run != 1 || wait != 1 || running || waiting) exit 1 }
        '
    done
    test "$pass" = 2 || sleep 3
done
scontrol release "$queued"
scancel --full "$SLURM_JOB_ID"
