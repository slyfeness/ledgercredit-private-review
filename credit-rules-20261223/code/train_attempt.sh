source env.sh
unset GRPO_CHECKPOINT_SMOKE GRPO_CKPT_DIAG
test "$SLURM_JOB_ID" = 246580
test -f CONFIGURED
test -z "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)"
export BENCH_RUN_DIR=$1 GRPO_KV_FRACTION=$2 RESUME_CHECKPOINT=$3
export PYTHONPATH="$W" OUTCOME PRE DS_TIMES="$BENCH_RUN_DIR/retrieval.jsonl" TOPK=3 PORT=8000
mkdir -m700 "$BENCH_RUN_DIR"
date -u > "$BENCH_RUN_DIR/START_UTC"
if test -n "$RESUME_CHECKPOINT"; then printf "%s\n" "$RESUME_CHECKPOINT" > "$BENCH_RUN_DIR/RESUMED_FROM"; fi
echo "$SLURM_JOB_ID.$SLURM_STEP_ID" > "$BENCH_RUN_DIR/STEP"
bash judge_service.sh >"$BENCH_RUN_DIR/judges.start" 2>&1 &
judge_pid=$!
(
 source "$E/env.sh"
 exec "$ep" -u "$W/backend.py"
) >"$BENCH_RUN_DIR/retriever.log" 2>&1 &
retrieval_pid=$!
cleanup(){
 for pid in "$judge_pid" "$retrieval_pid";do kill "$pid" 2>/dev/null || true;done
 wait "$judge_pid" "$retrieval_pid" 2>/dev/null || true
}
trap cleanup EXIT
"$E/wait_ready.sh"
curl -q --noproxy '*' -fsS --max-time 120 -H 'Content-Type: application/json' -d '{"resident":false}' http://127.0.0.1:8000/go2/retrieval-residency > "$BENCH_RUN_DIR/retrieval-initial.json"
for ((t=0;t<360;t++));do
 test ! -f "$BENCH_RUN_DIR/JUDGES_READY" || break
 kill -0 "$judge_pid"
 sleep 2
done
test -f "$BENCH_RUN_DIR/JUDGES_READY"
(cd "$OUTCOME";sha256sum -c SHA256SUMS)
(cd "$S";sha256sum -c SCREEN.sha256)
bash protect.sh
rc=0
bash actual.sh "$BENCH_RUN_DIR" cw speed 4B 1 3 four >"$BENCH_RUN_DIR/train.raw" 2>&1 || rc=$?
cleanup
trap - EXIT
for ((t=0;t<30;t++));do
 test -n "$(nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader,nounits)" || break
 sleep 1
done
nvidia-smi --id="$CUDA_VISIBLE_DEVICES" --query-gpu=index,memory.used --format=csv >"$BENCH_RUN_DIR/gpu-after.csv"
date -u > "$BENCH_RUN_DIR/END_UTC"
if test "$rc" != 0;then exit "$rc";fi
test -f "$BENCH_RUN_DIR/TRAIN_DONE"
