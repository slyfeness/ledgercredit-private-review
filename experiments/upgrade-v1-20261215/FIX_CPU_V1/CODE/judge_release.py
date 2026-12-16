#!/usr/bin/env python3
"""Wait for a dedicated Judge step and its reserved GPU devices to be idle."""
import argparse
import csv
import json
import subprocess
import time
from pathlib import Path
import re


def run(*argv):
    return subprocess.run(argv,check=True,capture_output=True,text=True,timeout=15).stdout


def memory_rows(text):
    result={}
    for device,memory in csv.reader(text.splitlines()):
        device=device.strip()
        if not device.startswith("GPU-") or device in result:
            raise ValueError("Invalid or duplicate GPU UUID")
        result[device]=int(memory)
    return result


def inspect_release(step, baseline, exec_command=run):
    job=step.split(".")[0]
    queue=exec_command("squeue","--steps",f"--jobs={job}","--noheader","--format=%i")
    steps={line.strip().split()[0] for line in queue.splitlines() if line.strip()}
    accounting=exec_command("sacct","--noheader","--parsable2","--jobs",step,"--format=JobIDRaw,State")
    terminal_states={"BOOT_FAIL","CANCELLED","COMPLETED","DEADLINE","FAILED","NODE_FAIL","OUT_OF_MEMORY",
                     "PREEMPTED","REVOKED","TIMEOUT"}
    state=None
    for row in accounting.splitlines():
        name,_,value=row.partition("|")
        if name.strip()==step and value.strip():
            state=value.split()[0].rstrip("+")
            break
    devices=",".join(baseline)
    compute=exec_command("nvidia-smi",f"--id={devices}","--query-compute-apps=gpu_uuid,pid","--format=csv,noheader,nounits")
    memory=memory_rows(exec_command("nvidia-smi",f"--id={devices}","--query-gpu=uuid,memory.used","--format=csv,noheader,nounits"))
    if memory.keys()!=baseline.keys():
        raise ValueError("GPU set differs from reservation")
    pids=[]
    for fields in csv.reader(compute.splitlines()):
        if not fields or fields==["No running processes found"]:
            continue
        device,pid=(v.strip() for v in fields)
        if device not in baseline:
            raise ValueError("Unexpected GPU in compute-process reply")
        pids.append(int(pid))
    released=step not in steps and state in terminal_states and not pids and all(memory[d]<=baseline[d] for d in baseline)
    return dict(step=step,step_present=step in steps,accounting_state=state,compute_pids=pids,memory_mib=memory,idle_baseline_mib=baseline,released=released)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("step",help="Dedicated Judge allocation step, as JOB.STEP")
    parser.add_argument("baseline",type=Path,help="Pre-launch UUID and idle MiB, CSV without header")
    parser.add_argument("receipt",type=Path)
    parser.add_argument("--timeout",type=int,default=120)
    a=parser.parse_args()
    if not re.fullmatch(r"[1-9]\d*\.\d+",a.step):
        parser.error("Expected a numeric job.step, never a full job ID")
    baseline=memory_rows(a.baseline.read_text())
    if len(baseline)!=2:
        parser.error("Expected the two reserved Judge GPU UUIDs")
    deadline=time.monotonic()+a.timeout
    while True:
        state=inspect_release(a.step,baseline)
        a.receipt.write_text(json.dumps(state,indent=2)+"\n")
        if state["released"]:
            print("JUDGE_STEP_AND_BOTH_GPUS_RELEASED")
            return
        if time.monotonic()>=deadline:
            raise SystemExit("Judge release could not be verified. Retry remains blocked.")
        time.sleep(2)


if __name__=="__main__":
    main()
