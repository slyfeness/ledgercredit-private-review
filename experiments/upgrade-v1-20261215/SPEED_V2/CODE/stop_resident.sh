set -e
cd "$w/gpu-go2"
lock="$b/reports/SHARED_GPU_RESIDENT/WORKLOAD_227951.lock"
week="$b/projects/ledger-grpo-pilot/ledgercredit-quick-week-20261215"
squeue -h -j 227951 -o '%i %T %L %N' >logs/job-before.txt
squeue --steps -h -j 227951 -o '%i %j %N' >logs/steps-before.txt
grep -F '227951.21 bash gpu46' logs/steps-before.txt
grep -q '^START 227951.21 gpu46' "$w/wiring227951/logs/restored-judge.raw"
srun --jobid=227951 --overlap --exact --gres=none -N1 -n1 -c1 nvidia-smi --id=1,2,3,7 --query-gpu=index,uuid,memory.used --format=csv,noheader,nounits >logs/gpu-before.csv
if srun --jobid=227951 --overlap --exact --gres=none -N1 -n1 -c1 flock -n "$lock" true; then exit 71; fi
touch "$week/STOP_M2IND"
date -u +'%FT%TZ JUDGE_STOP_REQUESTED 227951.21' | tee -a logs/lifecycle.txt
scancel 227951.21
