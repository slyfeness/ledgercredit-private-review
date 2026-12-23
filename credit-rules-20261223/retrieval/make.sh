source env.sh
test "$SLURM_JOB_ID" = 246580
test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)"
IFS=, read -r -a cards <<<"$CUDA_VISIBLE_DEVICES"
test "${#cards[@]}" = 4
tag=$SLURM_JOB_ID.$SLURM_STEP_ID
echo "$tag" > CURRENT
df -h .
if ! test -s CPU.json;then "$ep" cpu.py;fi
work(){
 mode=$1
 pids=()
 for r in 0 1 2 3;do
  CUDA_VISIBLE_DEVICES="${cards[$r]}" "$ep" -u encode.py "$r" "$mode" > "logs/$mode.$tag.$r" 2>&1 &
  pids+=("$!")
 done
 status=0
 for pid in "${pids[@]}";do wait "$pid" || status=1;done
 test "$status" = 0
}
work pilot
"$ep" - <<'PY'
import json
a=[json.load(open(f'parts/{i:03}.json')) for i in range(4)]
speed=sum(x['rows'] for x in a)/max(x['seconds'] for x in a)
out=dict(shards=4,rows=sum(x['rows'] for x in a),rate=speed,estimate_hours=14177212/speed/3600)
print(out);json.dump(out,open('SPEED.json','w'))
if out['estimate_hours']>12:raise SystemExit(12)
PY
work rest
"$ep" -u finalize.py
