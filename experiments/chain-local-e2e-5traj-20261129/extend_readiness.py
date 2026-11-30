"""Extend this live run's readiness wait without restarting the model."""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import time
from urllib.request import build_opener, ProxyHandler

EXPECTED_MODEL="Qwen3.5-397B-A17B-GPTQ-Int4"


def identity(pid):
    key=Path("/proc")/str(pid)
    proc=key.joinpath("stat").read_text()
    rest=proc.rsplit(")",1)[1].split()
    argv=key.joinpath("cmdline").read_bytes().split(b"\0")
    return {"pid":pid,"state":rest[0],"parent":int(rest[1]),"pgrp":int(rest[2]),
            "start":rest[19],"argv":argv}


def run(root,server):
    boot=root/"batch-204800.log"
    assert "QWEN397B_STARTING" in boot.read_text() and "QWEN397B_READY" not in boot.read_text()
    proc=identity(server)
    argv=proc["argv"]
    assert b"vllm.entrypoints.openai.api_server" in argv and EXPECTED_MODEL.encode() in argv
    assert proc["pgrp"]==server
    port=int(argv[argv.index(b"--port")+1])
    controller=identity(proc["parent"])
    batch=identity(controller["parent"])
    exact=b"/var/spool/slurmd/job204800/slurm_script"
    assert exact in controller["argv"] and exact in batch["argv"]
    assert controller["pgrp"]==batch["pgrp"] and batch["pid"]==batch["pgrp"]
    assert controller["pid"]!=batch["pid"] and controller["state"] not in ("T","t")
    assert os.environ["SLURM_JOB_ID"]=="204800" and os.environ["SLURMD_NODENAME"]=="gpu10"
    receipt=root/"QWEN397B_READINESS_EXTENSION.json"
    assert not receipt.exists()
    opener=build_opener(ProxyHandler({}))
    start=time.monotonic()
    result={"batch":batch["pid"],"readiness_controller":controller["pid"],"model_server":server,
            "max_extra_wait_seconds":7200,"original_server_retained":True,"controller_resumed":False}
    def record():
        pending=receipt.with_suffix(".json.part")
        pending.write_text(json.dumps(result)+"\n")
        pending.replace(receipt)
    def interrupt(signum,_frame):
        raise InterruptedError(signum)
    signal.signal(signal.SIGTERM,interrupt)
    signal.signal(signal.SIGINT,interrupt)
    try:
        os.kill(controller["pid"],signal.SIGSTOP)
        result["waiting"]=True
        record()
        print("Polling controller paused; model server remains active.",flush=True)
        while time.monotonic()-start<7200:
            try:
                if identity(server)["start"]!=proc["start"]:
                    result["outcome"]="server_replaced"
                    break
            except FileNotFoundError:
                result["outcome"]="server_exited"
                break
            try:
                with opener.open(f"http://127.0.0.1:{port}/v1/models",timeout=3) as response:
                    models=json.load(response)["data"]
                if any(m["id"]==EXPECTED_MODEL and m["max_model_len"]==65536 for m in models):
                    result["outcome"]="server_ready"
                    break
            except (OSError,KeyError,ValueError):
                pass
            time.sleep(8)
        else:
            result["outcome"]="cap_reached"
    finally:
        current=identity(controller["pid"])
        assert current["start"]==controller["start"]
        os.kill(controller["pid"],signal.SIGCONT)
        result.update(waiting=False,controller_resumed=True,seconds=round(time.monotonic()-start,1))
        record()
        print("Polling controller resumed.",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("server",type=int)
    args=parser.parse_args()
    run(args.work,args.server)

