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
    try:
        process.wait(timeout=45)
    except subprocess.TimeoutExpired:
        process.wait(timeout=45)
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
                 r"Insufficient.*cache|resource exhausted|KV cache.*(?:no|cannot)|No available memory for the cache blocks|maximum model length.*KV cache|free memory on device.*desired GPU memory",text,re.I):
        return "memory_environment"
    if re.search(r"MTP_PRECONDITION_UNAVAILABLE|AF_UNIX|ninja.*not found|ModuleNotFoundError|FileNotFoundError|No such file|Address already in use|"
                 r"Connection refused|Bus error|No space left on device|timed out|MTP_PRECONDITION_UNAVAILABLE",text,re.I):
        return "environment"
    return "unclassified"

def measure(name,engine,mode,size,pair,baseline,budget=75*60,gate_only=False):
    if os.environ.get("GO2_FAST_PROFILE") or os.environ.get("GO2_RECOVER_WINDOW")=="1" or os.environ.get("GO2_RETRIEVAL_DEVICE")=="cpu":
        deadline=None
    else:
        deadline=time.monotonic()+budget
    directory=ROOT/"cases"
    if os.environ.get("GO2_FAST_PROFILE"):
        directory=directory/"fast"/os.environ["GO2_FAST_PROFILE"]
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
        elif previous_status["status"]=="window_exhausted" and os.environ.get("GO2_RECOVER_WINDOW")=="1":
            stage=json.loads((last/"LAUNCH.json").read_text())["memory_stage"]
        elif os.environ.get("GO2_FAST_FINAL")=="1" and (last/"EXPORT_RETRY.json").is_file():
            assert "ValueError: Missing MuSiQue ID" in raw
            stage=3 if engine=="cw" else 0
        elif os.environ.get("GO2_RMPAD_NOW")=="1" and (last/"TELEMETRY_RETRY.json").is_file():
            assert "Object of type int64 is not JSON serializable" in raw
            stage=3 if engine=="cw" else 0
        elif os.environ.get("GO2_RMPAD_NOW")=="1" and (last/"CANCEL_REASON.json").is_file():
            reason=json.loads((last/"CANCEL_REASON.json").read_text())
            assert reason["read_timeout_log_lines"]>0
            stage=3 if engine=="cw" else 0
        elif previous_status["status"]=="environment" and previous_status.get("step") is None and "STEP: No such file or directory" in raw:
            stage=3 if engine=="cw" else 0
        elif previous_status["status"]=="environment" and "torch.distributed.DistNetworkError" in raw and "EADDRINUSE" in raw and not (last/"metrics.jsonl").exists():
            stamp("PORT_RETRY "+name)
            stage=3 if engine=="cw" else 0
        elif previous_status["status"]=="unclassified" and mode=="CW-GRPO" and "np.array(v) for k, v in reward_extra_infos_dict" in raw and "ValueError: setting an array element with a sequence" in raw and not (last/"metrics.jsonl").exists():
            stamp("RAGGED_METADATA_RETRY "+name)
            stage=3
        elif mode=="GiGPO" and engine=="cw" and previous_status["status"]=="unclassified" and "ValueError: Invalid SGLang multi-turn generation limit" in raw and not (last/"rollout-receipts.jsonl").exists():
            stamp("GI_ENV_SINGLE_CALL_RETRY "+name)
            stage=3
        elif mode=="GiGPO" and engine=="cw" and previous_status["status"]=="unclassified" and "AssertionError: timing in meta_dict1 and meta_dict2 are not the same object" in raw and not (last/"rollout-receipts.jsonl").exists():
            stamp("GI_TIMER_METADATA_RETRY "+name)
            stage=3
        elif (mode=="GiGPO" and engine=="cw" and size=="9B" and previous_status["status"]=="unclassified"
              and "b_export.py" in raw and "TypeError: Object of type bool is not JSON serializable" in raw
              and not (last/"metrics.jsonl").exists() and not (last/"gi-accumulation-0.jsonl").exists()):
            stamp("GIB_EXPORT_NUMPY_BOOL_RETRY "+name)
            stage=3
        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":
            return
    for attempt in range(len(previous)+1,5):
        remain=None if deadline is None else deadline-time.monotonic()
        if remain is not None and remain<60:
            stamp(f"CASE_BUDGET_EXHAUSTED {name}")
            return
        if os.environ.get("GO2_RMPAD_NOW")=="1":
            stage=3 if engine=="cw" else 0
        dest=directory/name/f"attempt-{attempt}"
        env=dict(os.environ)
        if gate_only:
            env["GO2_GATE_ONLY"]="1"
        if stage==3 and (ROOT.parent/"slurm/go2tilecpu-229946.log").read_text().count("LOGIT_TILES_CPU_OK")!=2:
            stamp(f"OPTIONAL_LOGIT_TILING_UNAVAILABLE {name}")
            return
        dest.mkdir(parents=True)
        retrieval_device = os.environ.get("GO2_RETRIEVAL_DEVICE","gpu")
        if mode!="speed" and os.environ.get("GO2_FAST_FINAL")!="1":
            retrieval_device = "cpu"
        (dest/"RETRIEVAL_DEVICE.txt").write_text(retrieval_device+"\n")
        if mode in ("CW-GRPO","EG-GRPO"):
            env.update(CW_JUDGE_URL=f"http://127.0.0.1:{PORT}/v1",CW_JUDGE_MODEL="Qwen3.8-27B")
        stamp(f"CASE_START {name} {attempt} memory_stage={stage}")
        process=spawn(18,dest/"train.raw","run_case.sh",dest,engine,mode,size,attempt,stage,pair,env=env)
        RUNNING[name]=(process,dest/"STEP")
        while True:
            remaining = None if deadline is None else deadline-time.monotonic()
            if remaining is not None and remaining<=0:
                kill(process,dest/"STEP")
                code=124
                break
            try:
                code=process.wait(timeout=45 if remaining is None else min(45,remaining))
            except subprocess.TimeoutExpired:
                continue
            break
        RUNNING.pop(name)
        text=(dest/"train.raw").read_text(errors="replace")
        enough=(dest/"DUMP_DONE.json").exists() if (mode!="speed" and os.environ.get("GO2_FAST_FINAL")!="1" or os.environ.get("GO2_FAST_EXPORT_ONLY")=="1") else (
            (dest/"metrics.jsonl").exists() and any(json.loads(l)["step"]==2
             for l in (dest/"metrics.jsonl").read_text().splitlines()))
        if gate_only:
            enough=("CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE" if engine=="cw" else "GI_PREFLIGHT_PASS_NO_UPDATE") in text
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
        if os.environ.get("GO2_RMPAD_NOW")=="1":
            return False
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
            retrieval_device=os.environ.get("GO2_RETRIEVAL_DEVICE","gpu")
            assert retrieval_device in ("cpu","gpu")
            stamp(f"RETRIEVAL_INDEX_DEVICE {retrieval_device}")
            start_service("retrieve",retrieval_device)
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
            (LOGS/"retrieve.raw").rename(LOGS/f"retrieve-{retrieval_device}-speed.raw")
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
