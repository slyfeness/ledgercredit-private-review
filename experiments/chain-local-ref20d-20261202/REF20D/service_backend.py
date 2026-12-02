"""Run the sealed stage-chain v1 with the existing Qwen serving configuration."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from threading import Event, Lock
from time import monotonic, sleep
from urllib.error import HTTPError
import hashlib
import json
import os
import shlex
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parent
for name in ("chain-local-e2e-v136-r46-20261130", "chain-local-e2e-v135-r451-20261130",
             "chain-local-e2e-v134-r45-20261129", "chain-local-e2e-v133-gen20-20261129"):
    sys.path.append(str(ROOT.parents[1] / name))

sys.path.insert(0,str(ROOT/'plan'))
import stage_chain as sc
from client_relay_r46 import SSH, REMOTE, Relay
from fast_r46 import ENDPOINTS, Sampler
from prepare_v12 import digest, read, write
from run_r451 import build_payload, parse
from run_v12 import summarize_response

JOB = "207439"
LOCATION = '/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-local-ref20d-20261202-revised'
WRAPPER = "/persist_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/control/resident-4gpu-pool-20261129/with_four_gpus.sh"
STAGES = ("pass1",)
READY = ROOT / "RESIDENT_READY_REF20D.json"
FROZEN = ROOT / "FROZEN_STAGE_V1.json"
PREFIX = "ledger-stage-v1-20261130-"
SERVICE_STEP = os.environ.get("REF20D_SERVICE_STEP", "")


def remote(command, *, check=True, timeout=27):
    return subprocess.run([*SSH, command], check=check, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=timeout)


def active_steps():
    return set(remote(f"squeue --steps -h -j {JOB} -o '%i'").stdout.splitlines())


def wait_ready():
    until = monotonic() + 900
    while monotonic() < until:
        if SERVICE_STEP not in active_steps():
            raise RuntimeError("The Stage V1 service step exited before readiness")
        result = remote(f"cat {LOCATION}/runtime/RESIDENT_READY_R46.json", check=False)
        if result.returncode == 0:
            ready = json.loads(result.stdout)
            assert ready["job"] == JOB and f"{JOB}.{ready['step']}" == SERVICE_STEP
            assert len(ready["replicas"]) == 2 and all(
                r["context"] == 98304 and r["finish_reason"] == "stop" for r in ready["replicas"])
            return ready
        sleep(11)
    raise TimeoutError("Stage V1 service readiness timed out")

