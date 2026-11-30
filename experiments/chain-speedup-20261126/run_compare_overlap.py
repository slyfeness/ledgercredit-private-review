"""Run the six-case comparison through the frozen v13.4 runner."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from time import monotonic
from urllib.parse import urlsplit
import json
import os
import sys

from chain_extractor import direct_post
from chain_extractor_v2 import judge
from v113_cache import prefix_delta, prefix_snapshot
from v113_runner import atomic, dump
import v113_runner
from v131_q0 import WIRE
from v134_input import load
from v134_main import write_pair
import v134_pair
import run_reader_test as reader
from resume_judge import ResumeJudge

IDS = ("205", "18", "853", "270", "301", "183")
MODEL = "Qwen3.5-397B-A17B-GPTQ-Int4"
PHASES = ("Q2", "Q4")


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def clean_request(body):
    return {**body, "model": MODEL}


def endpoints(work):
    receipt = json.loads((work / "SERVICE_RECEIPT.json").read_bytes())
    if (receipt["job"], receipt["model"], receipt["tp"], receipt["replicas"],
        receipt["context"], receipt["prefix_cache"]) != (os.environ["SLURM_JOB_ID"], MODEL, 4, 1, 65536, True):
        raise RuntimeError("unexpected comparison service")
    endpoint, = receipt["endpoints"]
    url = urlsplit(endpoint)
    if (url.scheme, url.hostname, url.path) != ("http", "127.0.0.1", "/v1"):
        raise RuntimeError("expected a loopback service")
    return [endpoint]


def smoke(work, prior, endpoint):
    selected = {phase: [] for phase in PHASES}
    for q in IDS:
        for row in rows(prior / "STATE" / f"{q}__rep1" / "a.jsonl"):
            for phase, calls in (("Q2", row["calls"]["Q2"]), ("Q4", [row["calls"]["Q4"]])):
                for call in calls:
                    if len(selected[phase]) < 5:
                        request = call["attempts"][0]["receipt"]["request"]
                        selected[phase].append((q, row["step"], clean_request(request)))
    assert all(len(batch) == 5 for batch in selected.values())

    def run(item):
        phase, q, step, body = item
        attempts = []
        for _ in range(2):
            status, raw = direct_post(endpoint, body, 1800)
            reason, parsed, thinking = None, None, False
            if status == 200:
                try:
                    choice = json.loads(raw)["choices"][0]
                    reason = choice["finish_reason"]
                    parsed = json.loads(choice["message"]["content"] or "null")
                    thinking = bool(choice["message"].get("reasoning") or choice["message"].get("reasoning_content"))
                except (TypeError, ValueError, KeyError, IndexError):
                    pass
            attempts.append({"status": status, "finish_reason": reason, "valid_json": isinstance(parsed, dict),
                             "thinking_observed": thinking, "raw_response": raw})
            if reason != "length":
                break
        return {"phase": phase, "query_id": q, "step": step, "request": body, "attempts": attempts,
                "passed": status == 200 and reason != "length" and isinstance(parsed, dict)}

    with ThreadPoolExecutor(max_workers=10) as pool:
        cases = list(pool.map(run, ((phase, *row) for phase, batch in selected.items() for row in batch)))
    atomic(work / "SMOKE.json", dump({"q2": sum(r["passed"] and r["phase"] == "Q2" for r in cases),
        "q4": sum(r["passed"] and r["phase"] == "Q4" for r in cases), "cases": cases}) + "\n")
    if not all(r["passed"] for r in cases):
        raise RuntimeError("at least one frozen Q2/Q4 smoke request did not return a JSON object")


def copy_baseline(work, source):
    receipt = json.loads((source / "VERIFIED.json").read_bytes())
    src = source / "results_v134"
    dst = work / "oss_v134"
    relative = []
    for q in IDS:
        tid = f"{q}__rep1"
        relative += [f"CHAIN/{tid}/{v}.md" for v in ("a", "b")]
        relative += [f"STATE/{tid}/{v}.jsonl" for v in ("a", "b")]
        relative += [f"CONFIDENCE/{tid}/CONFIDENCE.jsonl"]
    for name in relative:
        assert sha256((src / name).read_bytes()).hexdigest() == receipt["files"][name]
        destination = dst / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(src / name, destination)
    atomic(work / "OSS_PROVENANCE.json", dump({"revision": json.loads((work.parent / "V134_BASELINE_COMMIT.json").read_bytes())["commit"],
        "source": str(source), "subset": list(IDS), "files": len(relative),
        "full_group_receipt": json.loads((source / "RUN_RECEIPT.json").read_bytes())}) + "\n")


def chain(control, source, prior_inputs, work, urls):
    prompts, old, _, metadata, hashes = load(control, prior_inputs)
    frozen = {case["query_id"]: case for case in old}
    cases = [frozen[q] for q in IDS]
    v134_pair.WIRE = {**WIRE, "model": MODEL}
    cache = prefix_snapshot(urls)
    started = monotonic()
    completed = {}
    progress_path = work.parent / "speedup" / "REUSE.json"

    def record_progress(reused, new):
        atomic(progress_path, dump({"reused": reused, "new": new}) + "\n")

    judge_client = ResumeJudge(on_progress=record_progress)
    with ThreadPoolExecutor(max_workers=32) as documents, ThreadPoolExecutor(max_workers=12) as runs:
        pending = {runs.submit(v134_pair.execute, work, case, metadata[q], variant, urls[0],
                               prompts, judge_client, documents,
                               overlap_within_step=True): (case["trajectory_id"], variant)
                   for case, q in zip(cases, IDS, strict=True) for variant in ("a", "b")}
        for future in as_completed(pending):
            tid, variant = pending[future]
            completed[(tid, variant)] = future.result()
            print(f"chain {tid} {variant} {len(completed[(tid, variant)])}", flush=True)
            if (tid,"a") in completed and (tid,"b") in completed:
                write_pair(work, tid, completed[(tid,"a")], completed[(tid,"b")])
    assert len(completed) == 12
    requests = sum(len(call["attempts"]) for rows in completed.values() for row in rows
                   for _, call in v134_pair.calls_of(row))
    assert requests == judge_client.reused + judge_client.new
    record_progress(judge_client.reused, judge_client.new)
    intervals = [(datetime.fromisoformat(a["receipt"]["started_utc"]), a["receipt"]["elapsed_seconds"])
                 for rows in completed.values() for row in rows
                 for _, call in v134_pair.calls_of(row) for a in call["attempts"]]
    wall = (max(start + timedelta(seconds=duration) for start, duration in intervals)
            - min(start for start, _ in intervals)).total_seconds()
    summary = {"runs": len(completed), "cases": list(IDS), "requests": requests,
               "stages": sum(map(len, completed.values())), "seconds": round(wall, 2),
               "seconds_after_switch": round(monotonic() - started, 2),
               "resumed_requests": judge_client.reused, "new_requests": judge_client.new,
               "prefix_cache": prefix_delta(cache, prefix_snapshot(urls)), "frozen_hashes": hashes}
    (work / "results_v134").rename(work / "qwen_v134")
    atomic(work / "CHAIN_RECEIPT.json", dump(summary) + "\n")


def main(control, prior_inputs, source, reader_control, reader_input, work):
    work.mkdir(exist_ok=True, parents=True)
    urls = endpoints(work)
    assert len(urls) == 1
    assert json.loads((work / "OSS_PROVENANCE.json").read_bytes())["subset"] == list(IDS)
    passed = json.loads((work / "SMOKE.json").read_bytes())
    assert (passed["q2"], passed["q4"]) == (5, 5)
    chain(control, source, prior_inputs, work, urls)
    reader_work = work / "reader_run"
    reader_work.mkdir(exist_ok=True)
    (reader_work / "inputs").symlink_to(reader_input / "inputs", target_is_directory=True)
    copyfile(work / "SERVICE_RECEIPT.json", reader_work / "SERVICE_RECEIPT.json")
    reader.WIRE = {**reader.WIRE, "model": MODEL}
    v113_runner.endpoints = endpoints
    reader.main(reader_control, reader_work)
    (reader_work / "results").rename(work / "reader_qwen")
    assert sum(len(rows(p)) for p in (work / "reader_qwen").glob("*.jsonl")) == 308
    atomic(work / "COMPARE_RECEIPT.json", dump({"complete": True, "chain_cases": 6,
        "reader_cases": 308, "model": MODEL}) + "\n")


if __name__ == "__main__":
    main(*(Path(s) for s in sys.argv[1:]))

