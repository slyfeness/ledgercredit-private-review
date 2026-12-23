"""Sequential on-policy FAST_PIPE measurements inside the existing four-card job."""
import fcntl,json,os,subprocess,time
from pathlib import Path
import resume as runtime

root=Path.cwd()
speed_cases=("CW-GRPO-base-4B","CW-GRPO-base-9B","GiGPO-4B","GiGPO-9B")


def has_second_step(name):
    for file in (root/"cases"/name).glob("attempt-*/metrics.jsonl"):
        if any(json.loads(row)["step"]==2 for row in file.read_text().splitlines()):
            return True
    return False


def environment(profile,tp,fraction,offload=False,eager=False):
    os.environ.update(GO2_FAST_PROFILE=profile,GO2_FAST_TP=str(tp),GO2_FAST_MEM=str(fraction),
                      GO2_FAST_OFFLOAD=str(int(offload)),GO2_FAST_EAGER=str(int(eager)))


def measure(name,size,engine,tp,baseline,fractions,label):
    for i,fraction in enumerate(fractions):
        environment(f"{label}-tp{tp}-{i+1}",tp,fraction,offload=i>0,eager=engine=="gi" and i>0)
        if runtime.measure(name,engine,"speed",size,"four",baseline):
            return True
    return False


def equivalence():
    baseline=runtime.gpu_memory()
    for tag in ("4B","9B"):
        if not has_second_step("CW-GRPO-base-"+tag):
            continue
        cmd=runtime.SRUN+["--gres=gpu:1","-c12","bash",str(root/"code/fast_pack.sh"),tag]
        with (root/"logs"/f"equivalence-{tag}.raw").open("w") as out:
            completed=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT)
        runtime.require_idle(baseline,"equivalence-"+tag)
        if completed.returncode:
            data=(root/"logs"/f"equivalence-{tag}.raw").read_text(errors="replace")
            mode=runtime.classify(data)
            if mode in ("algorithm_or_numeric","unclassified"):
                raise RuntimeError("FAST packing equivalence failed before producing numbers")
            runtime.stamp("FAST_PACK_ENVIRONMENT_FAILURE "+tag)


def main():
    receipt=json.loads((root/"logs/TERMINAL.json").read_text())
    assert receipt["reason"]=="complete"
    assert any(json.loads(p.read_text())["accepted"]
               for p in (root/"cases/gate/CW-GRPO-base-4B").glob("attempt-*/delta-1.json"))
    reason="complete"
    with runtime.LOCK.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert runtime.state().startswith("227951 RUNNING ")
        initial=runtime.gpu_memory()
        assert all(v<=16 for v in initial.values())
        try:
            equivalence()
            environment("fast-retrieval",1,.37)
            runtime.start_service("retrieve","gpu")
            runtime.health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            runtime.warm_retrieval()
            baseline=runtime.gpu_memory()
            for name in speed_cases:
                size=name.rsplit("-",1)[1]
                engine="cw" if name.startswith("CW-") else "gi"
                fractions=(.37,.35) if engine=="cw" and size=="4B" else (.43,.41) if engine=="cw" else (.55,.59)
                for tp in (1,) if size=="4B" else (1,2):
                    measure(name,size,engine,tp,baseline,fractions,"fast")
            measure("CW-GRPO-base-4B","4B","cw",1,baseline,(.37,),"mtp")
        except Exception as err:
            reason=str(err)
            raise
        finally:
            for proc,marker in list(runtime.RUNNING.values()):
                runtime.kill(proc,marker)
            runtime.stop_service("retrieve")
            runtime.require_idle(initial,"fast-final")
            (root/"logs/FAST_TERMINAL.json").write_text(json.dumps({"reason":reason,"job":runtime.state()})+"\n")


if __name__=="__main__":
    main()
