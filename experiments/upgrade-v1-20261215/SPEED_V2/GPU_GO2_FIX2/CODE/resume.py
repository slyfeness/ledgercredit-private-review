"""Run GPU_GO2 within the existing Slurm allocation and keep Judge off after teardown."""
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import time

BASE=Path("/file_storage01/home/weiyu/lanyi")
ROOT=BASE/"projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2"
LOGS=ROOT/"logs"
JOB="227951"
GPU=(1,2,3,7)
DEVICES=",".join(str(x) for x in GPU)
LOCK=BASE/f"reports/SHARED_GPU_RESIDENT/WORKLOAD_{JOB}.lock"
SRUN=["srun",f"--jobid={JOB}","--overlap","--exact","-N1","-n1"]
SERVICES={}
RUNNING={}
terminal_reason="complete"

def stamp(event):
    line=f'{time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())} {event}'
    with (LOGS/"lifecycle.txt").open("a") as out:
        out.write(line+"\n")
    print(line,flush=True)

def cpu(*cmd,check=True):
    return subprocess.run(SRUN+["--gres=none","-c1",*map(str,cmd)],
                          capture_output=True,text=True,timeout=45,check=check)

def state():
    return subprocess.check_output(["squeue","-h","-j",JOB,"-o","%i %T %L %N"],text=True).strip()

def active_step(step):
    output=subprocess.check_output(["squeue","--steps","-h","-j",JOB,"-o","%i"],text=True)
    return step in output.split()

def owned_step(path):
    if not path.exists():
        return None
    value=path.read_text().strip()
    if not re.fullmatch(r"227951\.\d+",value):
        raise ValueError("Unexpected Slurm step marker")
    return value

def spawn(cpu_count,log,script,*argv,env=None):
    with log.open("w") as out:
        return subprocess.Popen(SRUN+["--gres=gpu:4",f"-c{cpu_count}","bash",str(ROOT/"code"/script),
                                      *map(str,argv)],stdout=out,stderr=subprocess.STDOUT,env=env)

def kill(process, marker):
    step=owned_step(marker)
    if step and active_step(step):
        subprocess.run(["scancel",step],check=True)
    elif process.poll() is None:
        process.terminate()
    process.wait(timeout=90)
    if step and active_step(step):
        raise RuntimeError(f"Own workload {step} remains active after cancellation")

def gpu_memory():
    text=cpu("nvidia-smi",f"--id={DEVICES}","--query-gpu=index,memory.used","--format=csv,noheader,nounits").stdout
    values={int(r.split(",")[0]):int(r.split(",")[1]) for r in text.splitlines()}
    assert sorted(values)==list(GPU),values
    return values

def require_idle(baseline, suffix, allowance=32):
    for _ in range(35):
        readings=gpu_memory()
        if all(readings[k]<=baseline[k]+allowance for k in GPU):
            (LOGS/f"gpu-idle-{suffix}.json").write_text(json.dumps(readings)+"\n")
            return
        time.sleep(3)
    raise RuntimeError(f"GPU workload release could not be verified after {suffix}: {readings}")

def health(url,service,wait):
    process,_=SERVICES[service]
    end=time.monotonic()+wait
    while time.monotonic()<end and process.poll() is None:
        ok=cpu("curl","-q","--noproxy","*","-fsS","--max-time","2",url,check=False)
        if ok.returncode==0:
            stamp(f"{service.upper()}_READY")
            return
        time.sleep(4)
    raise RuntimeError(f"{service} failed to become ready. See {service}.raw")

def warm_retrieval():
    data='{"queries":["Synthetic retrieval initialization query"],"topk":3,"return_scores":true}'
    result=cpu("curl","-q","--noproxy","*","-fsS","--max-time","35","-H","Content-Type: application/json",
               "-d",data,"http://127.0.0.1:8000/retrieve")
    parsed=json.loads(result.stdout)
    if len(parsed["result"][0])!=3:
        raise RuntimeError("Retrieval initialization did not return expected document count")
    stamp("RETRIEVAL_PREWARM_COMPLETE")

def start_service(name,*args):
    marker=LOGS/(name+".STEP")
    if marker.exists():
        marker.unlink()
    SERVICES[name]=(spawn(6 if name=="retrieve" else 4,LOGS/f"{name}.raw","services.sh",name,*args),marker)

def stop_service(name):
    if name in SERVICES:
        process,marker=SERVICES.pop(name)
        kill(process,marker)
        stamp(f"{name.upper()}_ENDED {owned_step(marker)}")

def classify(text):
    if re.search(r"PADMASK_NUMERIC_STOP|non.finite|CUDA error: device.side assert|GO2_NUMERIC_STOP|(?:loss|grad|logprob|advantage).{0,40}\bNaN\b|"
                 r"mask differs|sampled token IDs|logprob IDs differ|response exceeded|template changes|"
                 r"Sizes of tensors must match|shape mismatch|algorithm mismatch",text,re.I):
        return "algorithm_or_numeric"
    if re.search(r"out of memory|OutOfMemoryError|not enough.*(?:memory|KV cache)|free memory.*gpu_memory_utilization|"
                 r"Insufficient.*cache|resource exhausted|KV cache.*(?:no|cannot)",text,re.I):
        return "memory_environment"
    if re.search(r"AF_UNIX|ninja.*not found|ModuleNotFoundError|FileNotFoundError|No such file|Address already in use|"
                 r"Connection refused|Bus error|No space left on device|timed out",text,re.I):
        return "environment"
    return "unclassified"

def measure(name,engine,mode,size,pair,baseline,budget=75*60,gate_only=False):
    deadline=time.monotonic()+budget
    directory=ROOT/"cases"
    if gate_only:
        directory=directory/"gate"
    previous=sorted((directory/name).glob("attempt-*"))
    stage=3 if engine=="cw" else 0
    if previous:
        last=previous[-1]
        receipt=last/"STATUS.json"
        if not receipt.exists():
            raise RuntimeError(f"Previous attempt has no receipt: {last}")
        previous_status=json.loads(receipt.read_text())
        if previous_status["status"]=="completed":
            return True
        if previous_status["status"]=="algorithm_or_numeric":
            raise RuntimeError(f"Previous attempt reported an algorithm or numerical failure: {last}")
        raw=(last/"train.raw").read_text(errors="replace")
        tool_failure="KeyError: 'format_search_query'" in raw
        context_shortfall=bool(re.search(r"Input length .* exceeds the maximum allowed length",raw))
        if previous_status["status"] == "memory_environment" or context_shortfall:
            stage=3 if engine=="cw" else 1
        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":
            return
    for attempt in range(len(previous)+1,5):
        remain=deadline-time.monotonic()
        if remain<60:
            stamp(f"CASE_BUDGET_EXHAUSTED {name}")
            return
        dest=directory/name/f"attempt-{attempt}"
        env=dict(os.environ)
        if gate_only:
            env["GO2_GATE_ONLY"]="1"
        if stage==3 and (ROOT.parent/"slurm/go2tilecpu-229946.log").read_text().count("LOGIT_TILES_CPU_OK")!=2:
            stamp(f"OPTIONAL_LOGIT_TILING_UNAVAILABLE {name}")
            return
        dest.mkdir(parents=True)
        if mode=="CW-GRPO":
            env.update(CW_JUDGE_URL=f"http://127.0.0.1:{PORT}/v1",CW_JUDGE_MODEL="Qwen3.8-27B")
        stamp(f"CASE_START {name} {attempt} memory_stage={stage}")
        process=spawn(18,dest/"train.raw","run_case.sh",dest,engine,mode,size,attempt,stage,pair,env=env)
        RUNNING[name]=(process,dest/"STEP")
        try:
            code=process.wait(timeout=remain)
        except subprocess.TimeoutExpired:
            kill(process,dest/"STEP")
            code=124
        RUNNING.pop(name)
        text=(dest/"train.raw").read_text(errors="replace")
        enough=(dest/"DUMP_DONE.json").exists() if mode!="speed" else (
            (dest/"metrics.jsonl").exists() and any(json.loads(l)["step"]==2
             for l in (dest/"metrics.jsonl").read_text().splitlines()))
        if gate_only:
            enough="CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE" in text
        status="completed" if code==0 and enough else "window_exhausted" if code==124 else classify(text)
        (dest/"STATUS.json").write_text(json.dumps({"code":code,"status":status,"attempt":attempt,
                                                    "step":owned_step(dest/"STEP")},indent=2)+"\n")
        gate=dest/"delta-1.json"
        if name=="CW-GRPO-base-4B" and gate.exists() and not json.loads(gate.read_text())["accepted"]:
            status="algorithm_or_numeric"
        stamp(f"CASE_END {name} {attempt} {status}")
        if active_step(owned_step(dest/"STEP")):
            raise RuntimeError(f"The training step still exists for {name}, attempt {attempt}")
        require_idle(baseline,f"{name}-{attempt}",allowance=768)
        if status in ("algorithm_or_numeric","unclassified"):
            raise RuntimeError(f"Algorithm or numerical failure in {name}; see final attempt log")
        if status=="completed":
            return True
        if status=="memory_environment" and stage<3:
            stage=3 if engine=="cw" else stage+1
            continue
        # CW already runs minimum microbatch with offload and checkpointing enabled.
        # A further environment retry requires a known fix.
        return

PORT=18613

def main():
    import sys
    targets=set(sys.argv[1:])
    global terminal_reason
    with LOCK.open("a") as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        stamp("GO2_LOCK_ACQUIRED")
        initial=gpu_memory()
        if any(v>16 for v in initial.values()):
            raise RuntimeError(f"Unexpected workload before GPU_GO2: {initial}")
        try:
            start_service("retrieve","gpu")
            health("http://127.0.0.1:8000/openapi.json","retrieve",480)
            warm_retrieval()
            baseline=gpu_memory()
            if not measure("CW-GRPO-base-4B","cw","speed","4B","four",baseline,gate_only=True):
                raise RuntimeError("CW POSPAD pre-update gate did not finish")
            for name,engine,size in (("CW-GRPO-base-4B","cw","4B"),("CW-GRPO-base-9B","cw","9B"),
                                     ("GiGPO-4B","gi","4B"),("GiGPO-9B","gi","9B")):
                if not targets or name in targets:
                    measure(name,engine,"speed",size,"four",baseline)
            stop_service("retrieve")
            require_idle(initial,"gpu-retrieval-before-wiring")
            (LOGS/"retrieve.raw").rename(LOGS/"retrieve-gpu-speed.raw")
            if not targets or targets & {"WIRE-GRPO-4B","WIRE-CW-GRPO-4B"}:
                start_service("retrieve","cpu")
                health("http://127.0.0.1:8000/openapi.json","retrieve",480)
                baseline=gpu_memory()
            if not targets or "WIRE-GRPO-4B" in targets:
                measure("WIRE-GRPO-4B","cw","GRPO","4B","four",baseline,budget=60*60)
            if not targets or "WIRE-CW-GRPO-4B" in targets:
                start_service("judge",PORT)
                health(f"http://127.0.0.1:{PORT}/v1/models","judge",480)
                measure("WIRE-CW-GRPO-4B","cw","CW-GRPO","4B","two",gpu_memory(),budget=60*60)
                stop_service("judge")
                require_idle(baseline,"temporary-judge")
        except Exception as failure:
            terminal_reason=str(failure)
            stamp(f"GO2_ERROR {terminal_reason}")
        finally:
            for process, marker in list(RUNNING.values()):
                kill(process,marker)
            stop_service("judge")
            stop_service("retrieve")
            require_idle(initial,"final")
            (LOGS/"job-final.txt").write_text(state()+"\n")
            with (LOGS/"steps-final.txt").open("w") as out:
                subprocess.run(["squeue","--steps","-h","-j",JOB,"-o","%i %j %N"],stdout=out,check=True)
            (LOGS/"TERMINAL.json").write_text(json.dumps({"reason":terminal_reason,"job":state()},indent=2)+"\n")
            stamp("GO2_FINISHED_RESIDENT_JUDGE_OFF")
    if terminal_reason!="complete": raise SystemExit(1)

if __name__=="__main__":
    main()
