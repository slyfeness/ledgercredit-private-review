"""Pause only the original Judge caller and resume using its receipt directories."""
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, build_opener
import json
import os
import re
import signal
import sys

from run_compare_overlap import main as compare


def utc():
    return datetime.now(timezone.utc).isoformat()


def save(path, fields):
    temp = path.with_suffix(".json.part")
    temp.write_text(json.dumps(fields) + "\n", encoding="utf-8")
    temp.replace(path)


def original_client(script, result_dir, target_step):
    matches = []
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            cmd = (proc / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")
            if len(cmd) == 8 and cmd[1].decode() == str(script) and cmd[-1].decode() == str(result_dir):
                env = (proc / "environ").read_bytes().split(b"\0")
                if b"SLURM_JOB_ID=198830" in env and f"SLURM_STEP_ID={target_step}".encode() in env:
                    matches.append(int(proc.name))
        except (OSError, ValueError):
            continue
    pid, = matches
    return pid


def traffic(endpoint, opener):
    with opener.open(endpoint.removesuffix("/v1") + "/metrics", timeout=5) as response:
        metrics = response.read().decode()
    counts = []
    for key in ("running", "waiting"):
        rows = re.findall(r"^vllm:num_requests_" + key + r"(?:\{[^\n]*\})? ([0-9.eE+-]+)$",
                          metrics, re.M)
        if not rows:
            raise RuntimeError(f"missing vLLM {key} metric")
        counts.append(int(sum(map(float, rows))))
    return counts


def main(control, frozen, prior, reader_control, reader_input, work, old_control):
    area = work / "speedup"
    result_dir = work / "results"
    assert os.environ["SLURM_JOB_ID"] == "198830"
    gate = json.loads((area / "REPLAY_RECEIPT.json").read_bytes())
    assert (gate["a"], gate["b"], gate["missing"], gate["record_differences"],
            gate["derived_differences"]) == (44, 10, 0, 0, 0)
    restart = json.loads((area / "RESTART_RECEIPT.json").read_bytes())
    assert restart["restart"] == {"reused": 3, "new": 0}
    assert not (area / "CUTOVER.json").exists() and not (result_dir / "CHAIN_RECEIPT.json").exists()
    service = json.loads((result_dir / "SERVICE_RECEIPT.json").read_bytes())
    endpoint, = service["endpoints"]
    addr = urlsplit(endpoint)
    assert service["tp"] == 4 and addr.scheme == "http" and addr.hostname == "127.0.0.1"
    assert addr.path == "/v1"
    opener = build_opener(ProxyHandler({}))
    with opener.open(endpoint + "/models", timeout=5) as reply:
        assert service["model"] in {model["id"] for model in json.load(reply)["data"]}
    pid = original_client(old_control / "run_compare.py", result_dir, service["step"])
    pidfd = os.pidfd_open(pid)
    started_compare = False
    paused = False
    try:
        signal.pidfd_send_signal(pidfd, signal.SIGSTOP)
        paused = True
        for _ in range(30):
            if Path(f"/proc/{pid}/stat").read_text().rpartition(") ")[2][:1] == "T":
                break
            sleep(0.1)
        else:
            raise RuntimeError("original client did not stop")
        cutover = {"utc": utc(), "original_client_pid": pid, "service_step": service["step"],
                   "client_step": os.environ["SLURM_STEP_ID"],
                   "saved_receipts": sum(1 for _ in (result_dir / "attempts").glob("*/*/*/*.json")),
                   "active_at_pause": traffic(endpoint, opener)}
        save(area / "CUTOVER.json", cutover)
        print(json.dumps(cutover), flush=True)
        deadline = monotonic() + 1800
        while traffic(endpoint, opener) != [0, 0]:
            if monotonic() > deadline:
                raise TimeoutError("the in-flight requests did not drain")
            sleep(3)
        save(area / "RESUME_START.json", {"utc": utc()})
        started_compare = True
        compare(control, frozen, prior, reader_control, reader_input, result_dir)
        completed = json.loads((result_dir / "COMPARE_RECEIPT.json").read_bytes())
        assert completed["complete"] and completed["reader_cases"] == 308
        chain = json.loads((result_dir / "CHAIN_RECEIPT.json").read_bytes())
        assert chain["resumed_requests"] == cutover["saved_receipts"]
        save(area / "CLIENT_COMPLETE.json", {"utc": utc(), "exit": 0, "chain": chain})
    finally:
        if paused:
            # The original launcher restores gpt-oss when its caller exits.
            signal.pidfd_send_signal(pidfd, signal.SIGKILL if started_compare else signal.SIGCONT)
        os.close(pidfd)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
