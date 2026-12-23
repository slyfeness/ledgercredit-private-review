"""Exercise the launch chain with only cluster, service, and training boundaries faked."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from tempfile import mkdtemp

ROOT=Path(os.environ["W"])
BASE_RUN=Path(os.environ["BASE_RUN"])
SCRATCH=Path(mkdtemp(prefix="b-deep-",dir=ROOT/"tmp"))
WR=SCRATCH/"work"
BASE=SCRATCH/"grpo-fixture"
ORIGIN=BASE/BASE_RUN.name
RUN=BASE/"run-resume-40-20261223T022158"
BIN=SCRATCH/"fixture-bin"
REQUESTS=SCRATCH/"srun.jsonl"

def put(path,text,executable=False):
    path.write_text(text)
    if executable:
        path.chmod(0o700)

def stub(name,text):
    destination=BIN/name
    put(destination,"#!/bin/bash\nset -euo pipefail\n"+text,executable=True)

def build():
    for path in (WR,WR/"tmp",WR/"logs",WR/"cache",WR/"data",WR/"trace",ORIGIN,RUN,BIN):
        path.mkdir(parents=True,exist_ok=True)
    for suffix in ("*.py","*.sh","*.yaml"):
        for path in ROOT.glob(suffix):
            shutil.copy2(path,WR/path.name)
    for name in ("LAUNCH_SETTINGS.json","train.parquet","val.parquet","split.json"):
        (WR/name).symlink_to((ROOT/name).resolve(strict=True))
    for name in ("catalog.json","seed-ordered.json","seed-ordered-provenance.json"):
        (WR/"data"/name).symlink_to((ROOT/"data"/name).resolve(strict=True))
    shutil.copytree(ROOT/"verl",WR/"verl",symlinks=True)
    for name in ("RESOLVED_CONFIG.yaml","validation.jsonl","groups.jsonl","monitor.jsonl",
                 "validation_observations.jsonl","global_step_40"):
        (ORIGIN/name).symlink_to((BASE_RUN/name).resolve(strict=True))
    put(RUN/"STEP","246580.213\n")
    put(RUN/"groups.jsonl",json.dumps(dict(step=41,validation=False,groups=[dict(qid="resumed-only")]))+"\n")
    put(BASE/"ACTIVE",str(RUN)+"\n")
    # Rebase routing constants only. Use the real parsing and queue logic.
    launch=WR/"launch_wr.sh"
    text=launch.read_text()
    assert text.count('BASE="$L/GRPO-IS4B-100"')==1
    text=text.replace('BASE="$L/GRPO-IS4B-100"',f'BASE="{BASE}"')
    text=text.replace('CH="$p/control/resident-4gpu-pool-20261129/with_four_gpus.sh"',f'CH="{BIN}/with_four_gpus.sh"')
    put(launch,text)
    make_stubs()

def make_stubs():
    stub("bash",r'''
if test "$(printenv FAKE_CASE || true)" = early-stop && test "$1" = "$W/wr_queue.sh";then
  exec /bin/bash -c 'script=$1; shift; sleep(){ SECONDS=$((SECONDS+$1)); }; source "$script" "$@"' "$1" "$@"
fi
exec /bin/bash "$@"
''')
    stub("srun",r'''
test "$1" = --jobid=246580
printf '%s\n' "$FAKE_CASE" >> "$FAKE_REQUESTS"
N=$(wc -l < "$FAKE_REQUESTS")
export SLURM_JOB_ID=246580 SLURM_STEP_ID=$((9000+N)) CUDA_VISIBLE_DEVICES=0,1,2,3
if test "$FAKE_CASE" = busy && ! test -e "$FAKE_SCRATCH/busy-tested";then
  touch "$FAKE_SCRATCH/busy-tested"
  export FAKE_OCCUPIED=1
fi
until test "$#" -eq 0 || test "$1" = bash;do shift;done
test "$#" -gt 0
exec "$@"
''')
    stub("sacct",r'''
[[ "$*" == *"-j 246580.213 "* ]] || exit 65
case "$FAKE_CASE" in
 early-stop) printf '%s\n' FAILED;;
 late-baseline)
   test ! -s "$FAKE_REQUESTS"
   test ! -e "$FAKE_BASE_RUN/TRAIN_DONE"
   test ! -e "$FAKE_BASE_RUN/END_UTC"
   date +%s > "$FAKE_SCRATCH/late-sacct-completed"
   (
     sleep 40
     printf '100\n' > "$FAKE_BASE_RUN/TRAIN_DONE"
     printf 'fixture teardown completed\n' > "$FAKE_BASE_RUN/END_UTC"
     date +%s > "$FAKE_SCRATCH/late-receipts-visible"
   ) </dev/null >/dev/null 2>&1 8>&- &
   printf '%s\n' COMPLETED;;
 normal)
   test ! -s "$FAKE_REQUESTS"
   test ! -e "$FAKE_BASE_RUN/TRAIN_DONE"
   test ! -e "$FAKE_BASE_RUN/END_UTC"
   printf '100\n' > "$FAKE_BASE_RUN/TRAIN_DONE"
   printf 'fixture teardown completed\n' > "$FAKE_BASE_RUN/END_UTC"
   touch "$FAKE_SCRATCH/normal-baseline-transition"
   printf '%s\n' RUNNING;;
 *) exit 64;;
esac
''')
    stub("with_four_gpus.sh",r'''
exec 9>"$FAKE_SCRATCH/mock-workload.lock"
flock -n 9 || exit 75
exec "$@"
''')
    stub("df",r"""
if [[ "$*" != "-B1 --output=avail /tmp" ]];then exec /usr/bin/df "$@";fi
# Just below the threshold, exactly at it, and recovery of free space on retry.
avail=17179869184
case "$FAKE_CASE" in
 normal) avail=8589934592;;
 low-disk) avail=8589934591;;
 low-retry) if [[ "$BENCH_RUN_DIR" == *-0 ]];then avail=8589934591;fi;;
esac
printf 'Avail\n%s\n' "$avail"
""")
    stub("nvidia-smi",r'''
case "$*" in
 *--query-compute-apps=pid*) if test "$(printenv FAKE_OCCUPIED || true)" = 1;then printf '%s\n' 98765;fi;;
 *--query-gpu=index,uuid*) printf 'index,uuid\n0,fixture-0\n1,fixture-1\n2,fixture-2\n3,fixture-3\n';;
 *--query-gpu=timestamp,index,memory.used*) printf '2026/12/22 00:00:00.000, 0, 0\n';;
 *--query-compute-apps=timestamp*) :;;
 *--query-gpu=index,memory.used*) printf 'index,memory.used\n0,0\n1,0\n2,0\n3,0\n';;
 *) exit 64;;
esac
''')
    stub("curl",r'''
test -s "$BENCH_RUN_DIR/FIXTURE_RETRIEVAL_READY" || exit 7
case "$*" in
 *127.0.0.1:8000/health*) printf '{"resident":true}\n';;
 *127.0.0.1:8000/go2/retrieval-residency*) printf '{"resident":false}\n';;
 *) exit 64;;
esac
''')
    put(WR/"judge_service.sh",r'''
source env.sh
printf 'fixture judge A ready\n' > "$BENCH_RUN_DIR/FIXTURE_JUDGE_A"
printf 'fixture judge B ready\n' > "$BENCH_RUN_DIR/FIXTURE_JUDGE_B"
touch "$BENCH_RUN_DIR/JUDGES_READY"
exec tail -f /dev/null
''')
    put(WR/"backend.py",r'''
import os
from pathlib import Path
import signal
(Path(os.environ["BENCH_RUN_DIR"])/"FIXTURE_RETRIEVAL_READY").write_text("fixture retrieval\n")
signal.pause()
''')
    main=WR/"verl/trainer/main_ppo.py"
    main.unlink()
    put(main,r'''
"""Test boundary: never import or run the real main_ppo."""
import json
import os
from pathlib import Path

from omegaconf import OmegaConf

os.environ["CUDA_VISIBLE_DEVICES"]=""
run=Path(os.environ["GO2_CASE"])
root=Path(os.environ["Z"])
for name in ("FIXTURE_JUDGE_A","FIXTURE_JUDGE_B","FIXTURE_RETRIEVAL_READY"):
    assert (run/name).is_file(),name
assert json.loads((run/"retrieval-initial.json").read_text())=={"resident":False}
cfg=OmegaConf.load(run/"RESOLVED_CONFIG.yaml")
env=cfg.ray_kwargs.ray_init.runtime_env.env_vars
settings=json.loads((root/"LAUNCH_SETTINGS.json").read_text())
assert env.CREDIT_RULE==settings["credit_rule"]
assert (root/"trace").is_dir()
cache,space=(run/"NODE_LOCAL_CACHE").read_text().splitlines()
assert env.TMPDIR==env.TMP==env.TEMP==cfg.ray_kwargs.ray_init._temp_dir==cache
assert os.environ["RAY_TMPDIR"]==cache and Path(cache).is_dir()
for key in ("TRITON_CACHE_DIR","TORCHINDUCTOR_CACHE_DIR","SGLANG_CACHE_DIR","FLASHINFER_WORKSPACE_BASE"):
    assert os.environ[key].startswith(cache+"/"),key
(run/"FIXTURE_CACHE_INODE").write_text(str(Path(cache).stat().st_ino))
assert env.GRPO_CONTINUATION==os.environ["FAKE_BASE_RUN"]
assert Path(env.GRPO_COMPARE_RUN).name=="run-060-restart"
from credit_runtime import expected_questions
base=Path(env.GRPO_COMPARE_RUN)
assert len(expected_questions(base,40))==16
assert expected_questions(base,41)=={"resumed-only"}
if env.CREDIT_RULE=="winrate":
    assert str(env.WR_BUFFER_STEPS)=="13"
else:
    for key in ("V4_LABELS","V4_WASTE","V4_SUBMIT","V4_SCALE"):
        assert env[key]==settings[key]
assert cfg.trainer.total_training_steps==100 and cfg.trainer.n_gpus_per_node==4
assert cfg.data.train_batch_size==16 and cfg.actor_rollout_ref.rollout.n==8
assert cfg.trainer.val_before_train is False
assert cfg.trainer.save_freq==10 and cfg.trainer.test_freq==20
case=os.environ["FAKE_CASE"]
resume=os.environ["RESUME_CHECKPOINT"]
cwd=run/"fixture-ray-cwd"
cwd.mkdir()
os.chdir(cwd)
import observe
from credit_startup import record_optimizer_entry
if resume:
    assert case=="resume"
    assert cfg.trainer.resume_mode=="resume_path" and cfg.trainer.resume_from_path==resume
    assert (run/"RESUMED_FROM").read_text().strip()==resume
    assert not (run/"validation.jsonl").exists()
else:
    observe.inherit_validation(cfg)
    base=Path(os.environ["GRPO_COMPARE_RUN"])
    for name in ("monitor.jsonl","validation_observations.jsonl"):
        lines=(base/name).read_text().splitlines(keepends=True)
        assert (run/name).read_text()=="".join(line for line in lines if json.loads(line)["step"]==0)
    assert (root/"STARTED.json").read_bytes()==(run/"STARTED.json").read_bytes()
    assert not (cwd/"STARTED.json").exists()
(run/"FIXTURE_MAIN_ENTERED").write_text(case+"\n")
if case in ("pre-retry","low-retry") and run.name.endswith("-0"):
    raise SystemExit(9)
record_optimizer_entry(None,(),{})
if case=="post-stop":
    raise SystemExit(9)
observe.complete(100)
''')

def check(wait_only=False):
    build()
    env=os.environ.copy()
    env.pop("WR_QUEUE_MODE",None)
    env.update(W=str(WR),BASE=str(BASE),BASE_RUN=str(ORIGIN),GRPO_CONTINUATION=str(RUN),FAKE_SCRATCH=str(SCRATCH),
               FAKE_REQUESTS=str(REQUESTS),FAKE_BASE_RUN=str(RUN),CH=str(BIN/"with_four_gpus.sh"),
               PATH=str(BIN)+":"+env["PATH"],CUDA_VISIBLE_DEVICES="")
    subprocess.run(["bash","b_check.sh"],cwd=WR,env=env,check=True)
    assert (WR/"CONFIGURED").is_file()
    shutil.copyfile(WR/"APPROVAL_CANDIDATE.sha256",WR/"APPROVED.sha256")
    report={}
    for case,result,n_runs,n_requests in [
        ("normal",0,1,1),("shm",0,1,1),("low-disk",0,1,1),("low-retry",0,2,2),("pre-retry",0,2,2),("post-stop",9,1,1),("busy",0,1,2),
        ("early-stop",1,0,0),("resume",0,1,1),("detached",0,1,1),("late-baseline",0,1,1),
    ]:
        if wait_only and case!="normal":
            continue
        before=set(WR.glob("run-*"))
        REQUESTS.write_text("")
        args=["bash",str(WR/"launch_wr.sh")]
        done=RUN/"TRAIN_DONE"
        ended=RUN/"END_UTC"
        if case in ("early-stop","late-baseline"):
            done.rename(RUN/f"FIXTURE_TRAIN_DONE-{case}")
            ended.rename(RUN/f"FIXTURE_END_UTC-{case}")
        elif case!="normal":
            put(done,"100\n")
            put(ended,"fixture teardown completed\n")
        if case=="resume":
            prior=WR/"run-resume-fixture"
            ckpt=prior/"global_step_20"
            ckpt.mkdir(parents=True)
            before.add(prior)
            put(ckpt/"RESUME_READY.json",'{"step":20}\n')
            for current in range(8,21):
                (prior/f"facts-{current}.json").symlink_to(ROOT/"replay"/f"facts-{current}.json")
            args.extend(("--resume",str(ckpt)))
        if case=="detached":
            args.append("--detach")
        # Only the isolated fixture may ever contain the manual override.
        flag=WR/"LOCAL_TMP_SHM"
        if case in ("shm","pre-retry","post-stop"):
            flag.touch()
        else:
            flag.unlink(missing_ok=True)
        env["FAKE_CASE"]=case
        begin=(WR/"control.log").stat().st_size if (WR/"control.log").is_file() else 0
        with (SCRATCH/f"{case}.log").open("w") as log:
            execution=subprocess.run(args,env=env,cwd=SCRATCH,stderr=subprocess.STDOUT,stdout=log,timeout=100)
        if case=="detached":
            deadline=time.monotonic()+75
            while time.monotonic()<deadline:
                if (WR/"QUEUE_HEARTBEAT").read_text().find("phase=exit-0")>=0 and (
                    WR/"control.log"
                ).read_text()[begin:].find("COMPLETED")>=0:
                    break
                time.sleep(.25)
            else:
                raise AssertionError(("Detached queue did not finish",str(SCRATCH)))
        runs=sorted(set(WR.glob("run-*"))-before)
        requests=REQUESTS.read_text().splitlines()
        control=(WR/"control.log").read_text()[begin:]
        assert (execution.returncode,len(runs),len(requests))==(result,n_runs,n_requests),(
            case,execution.returncode,len(runs),len(requests),str(SCRATCH))
        assert all((r/"FIXTURE_MAIN_ENTERED").is_file() for r in runs),(case,runs)
        assert all((r/"END_UTC").stat().st_size>0 for r in runs)
        if result==0:
            assert (runs[-1]/"TRAIN_DONE").read_text().strip()=="100"
        if case=="normal":
            assert (SCRATCH/"normal-baseline-transition").is_file()
        if case=="late-baseline":
            reported=int((SCRATCH/"late-sacct-completed").read_text())
            visible=int((SCRATCH/"late-receipts-visible").read_text())
            assert visible-reported>=40 and "WAITING_FOR_BASELINE_RECEIPTS" in control
            assert "BASELINE_STOPPED_WITHOUT_COMPLETE_RECEIPTS" not in control
        if case in ("pre-retry","low-retry"):
            assert not (runs[0]/"UPDATE_STARTED").exists() and "RETRYING_PREUPDATE_FAILURE" in control
        if case=="post-stop":
            assert (runs[0]/"UPDATE_STARTED").stat().st_size>0
            assert "TRAINING_STOPPED" in (WR/"ALERT").read_text()
        if case=="busy":
            assert "WAITING_FOR_WORKLOAD_LOCK" in control
        if case=="early-stop":
            assert "BASELINE_STOPPED_WITHOUT_COMPLETE_RECEIPTS" in (WR/"ALERT").read_text()
        if case=="resume" and json.loads((WR/"LAUNCH_SETTINGS.json").read_text())["credit_rule"]=="winrate":
            assert "Resume fit history verified 1664" in (SCRATCH/f"{case}.log").read_text()
        if case=="detached":
            started=next(line for line in control.splitlines() if "QUEUE_STARTED" in line)
            assert " ppid=1 " in started and " host=" in started,started
        report[case]=dict(exit=result,attempts=len(runs),fake_srun_calls=len(requests),
                          log=str(SCRATCH/f"{case}.log"),runs=[str(r) for r in runs])
        cache_checks=[]
        for r in runs:
            retry=r.name.endswith("-1")
            path,space=(r/"NODE_LOCAL_CACHE").read_text().splitlines()
            tmp=Path(path)
            shm=case in ("shm","low-disk","low-retry","post-stop") or (case=="pre-retry" and not retry)
            assert tmp.parent==Path("/dev/shm" if shm else "/tmp"),(case,r,space)
            avail=17179869184
            if case=="normal": avail=8589934592
            if case=="low-disk" or (case=="low-retry" and not retry): avail=8589934591
            assert space.split()[0]==f"tmp_free_bytes={avail}",space
            ok=(r/"TRAIN_DONE").exists()
            if shm and ok:
                assert not tmp.exists(),(case,tmp)
            else:
                assert tmp.stat().st_ino==int((r/"FIXTURE_CACHE_INODE").read_text())
                if not ok: assert path in (r/"ALERT").read_text()
            cache_checks.append(dict(path=path,space=space,success=ok,retained=tmp.exists()))
        report[case]["cache_checks"]=cache_checks
        if case=="late-baseline":
            report[case]["receipt_delay_seconds"]=visible-reported
        print("Deep launch fixture passed",case,flush=True)
    report["fixture"]=str(SCRATCH)
    report["mocked_boundaries"]=["srun","sacct","nvidia-smi","with_four_gpus",
                                 "both judges","retrieval service HTTP","main_ppo","df /tmp"]
    assert not (ROOT/"APPROVED.sha256").exists()
    filename="B_DEEP_WAIT_CPU.json" if wait_only else "B_DEEP_CPU.json"
    (ROOT/filename).write_text(json.dumps(report,indent=2)+"\n")

if __name__=="__main__":
    if sys.argv[1:] not in ([],["--wait-only"]):
        raise SystemExit("expected --wait-only or no arguments")
    check(wait_only=sys.argv[1:]==["--wait-only"])
