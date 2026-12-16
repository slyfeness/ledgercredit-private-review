#!/bin/bash
set -euo pipefail
cd "$z"
exec 9>>"$b/reports/SHARED_GPU_RESIDENT/WORKLOAD_227951.lock"
flock -n 9
test "$(squeue -h -j227951 -o '%i %T %N')" = '227951 RUNNING gpu46'
test "$(squeue -h --steps -j227951 -o '%i')" = '227951.batch'
exec srun --jobid=227951 --overlap --exact -N1 -n1 -c20 --gres=gpu:2 bash "$z/code/job.sh" "$@"
