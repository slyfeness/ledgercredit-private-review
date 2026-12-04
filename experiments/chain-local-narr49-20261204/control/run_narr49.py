"""Run frozen Narr 4.9 prompts in the same Slurm step as the model replicas."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import monotonic, sleep
from urllib.request import ProxyHandler, Request, build_opener

import narr44 as baseline
import narr48 as v48
from narr49 import build_m2, check_m3, cognition_messages, legacy_units, render_chain

ROOT = Path(__file__).resolve().parent
MODEL = "Qwen3.8-27B"
CONTEXT = 98304
PARALLEL = 24
PASSES = ("p1", "p2")
OPENER = build_opener(ProxyHandler({}))
PROMPTS = json.loads((ROOT / "PROMPTS.json").read_text(encoding="utf-8"))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    target = path.with_suffix(path.suffix + ".part")
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8", newline="\n")
    target.replace(path)


def post(address, route, content):
    req = Request(address + route, json.dumps(content).encode(),
                  headers={"Content-Type": "application/json"})
    with OPENER.open(req, timeout=3600) as result:
        return json.load(result)


def response_json(text):
    if not isinstance(text, str):
        return None
    from service_backend_narr48 import parse
    return parse(text).get("parsed")


def run_one(root, endpoints, number, job):
    kind, pass_id, tid, job_id, messages = job
    path = root / "RAW" / kind / pass_id / tid / (job_id + ".json")
    salt = f"ledger-n49-{kind}-{pass_id}-{tid}-{job_id}"
    address = endpoints[number % len(endpoints)]
    signature = sha256(json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    if path.exists():
        replay = read(path)
        if replay["messages_sha256"] != signature or replay["cache_salt"] != salt:
            raise ValueError(f"Request changed for {kind}/{pass_id}/{tid}/{job_id}")
        return replay
    settings = {"chat_template_kwargs": {"enable_thinking": True}}
    tokens = post(address, "/tokenize", {"model": MODEL, "messages": messages,
                                        "add_generation_prompt": True, **settings})["count"]
    if not 0 < tokens < CONTEXT:
        raise ValueError(f"Context capacity exceeded for {job_id}: {tokens}")
    payload = {"model": MODEL, "messages": messages, "max_tokens": CONTEXT - tokens,
               "temperature": .6, "top_p": .95, "cache_salt": salt, **settings}
    attempts = []
    began = monotonic()
    for index in range(1, 5):
        start = monotonic()
        reply = post(address, "/v1/chat/completions", payload)
        choice = reply["choices"][0]
        message = choice["message"]
        parsed = response_json(message.get("content"))
        thinking = message.get("reasoning_content") or message.get("reasoning") or ""
        ok = choice["finish_reason"] == "stop" and isinstance(parsed, dict)
        attempts.append({"attempt": index, "elapsed": monotonic()-start, "raw_response": reply,
                         "valid": ok, "finish_reason": choice["finish_reason"],
                         "thinking_chars": len(thinking)})
        if ok and (thinking or index > 1):
            break
    result = {"kind": kind, "pass": pass_id, "trajectory": tid, "job": job_id, "attempts": attempts,
              "messages_sha256": signature, "cache_salt": salt, "input_tokens": tokens,
              "request": payload, "parsed": parsed if ok else None, "elapsed": monotonic() - began}
    write(path, result)
    return result


def batch(root, endpoints, jobs, label):
    start = monotonic()
    outputs = []
    with ThreadPoolExecutor(max_workers=PARALLEL) as queue:
        pending = [queue.submit(run_one, root, endpoints, n, job) for n, job in enumerate(jobs)]
        from concurrent.futures import as_completed
        for f in as_completed(pending):
            outputs.append(f.result())
            print(f"{label}: {len(outputs)}/{len(jobs)} {outputs[-1]['job']}", flush=True)
    write(root / (label + "_TIMING.json"), {"wall_seconds": monotonic() - start, "requests": len(jobs)})
    return outputs


def input_jobs(input_dir, needs_dir, manifest, tids):
    jobs, by_id = [], {}
    for tid in tids:
        trace = v48.load_traj(input_dir, tid)
        needs = baseline.load_needs(needs_dir / (tid + ".json"))
        stop = manifest["roster"][tid]["stop"]
        by_id[tid] = trace, needs, stop
        units = legacy_units(trace, stop)
        for pass_id in PASSES:
            for first, last in v48.WINDOWS[tid]:
                msgs = v48.evidence_messages(PROMPTS["evidence"], trace, needs, first, last)
                jobs.append(("evidence", pass_id, tid, f"w{first:02}-{last:02}", msgs))
            for unit in units:
                msgs = cognition_messages(PROMPTS["cognition"]["system"], trace["question"], needs,
                                          unit, PROMPTS["cognition"]["user"])
                jobs.append(("cognition", pass_id, tid, unit["id"], msgs))
    return by_id, jobs


def assemble(root, sources, results):
    start = monotonic()
    index = {(x["kind"], x["pass"], x["trajectory"], x["job"]): x["parsed"] for x in results}
    ledgers = {}
    for tid, pass_id in product(sources, PASSES):
        trace, needs, stop = sources[tid]
        jobs, by_job = [], {}
        for first, last in v48.WINDOWS[tid]:
            name = f"w{first:02}-{last:02}"
            jobs.append({"job_id": name, "first": first, "last": last})
            by_job[name] = index["evidence", pass_id, tid, name]
        evidence, merge = v48.merge_evidence(trace, jobs, by_job, "C")
        cognition = {u["id"]: index["cognition", pass_id, tid, u["id"]] for u in legacy_units(trace, stop)}
        ledger = build_m2(trace, needs, stop, evidence, cognition)
        ledger["merge_audit"] = merge
        path = root / "M2" / pass_id / tid
        write(path / "LEDGER.json", ledger)
        (path / "CHAIN.md").write_text(render_chain(ledger), encoding="utf-8", newline="\n")
        ledgers[tid, pass_id] = ledger
    write(root / "ASSEMBLY_TIMING.json", {"wall_seconds": monotonic() - start})
    return ledgers


def m3_packet(m2):
    # The initial packet contains citations and candidates, with full passages available by ID.
    units = {uid: {k: v for k, v in unit.items() if k != "text"} for uid, unit in m2["units"].items()}
    catalog = [{"source": f["id"], "doc": f["doc"], "title": f["title"], "step": call,
                "status": f["status"], "available_for_lookup": bool(f["text"])}
               for call, row in m2["observations"].items() for f in row["firings"]]
    return {"chain": render_chain(m2, include_indices=False), "question": m2["question"],
            "needs": m2["frozen_needs"], "units": units, "requirements": m2["requirements"],
            "evidence": m2["evidence"], "raw_catalog": catalog, "terminal": m2["terminal"],
            "scope": m2["scope"]}


def select_sources(m2, requests):
    reads, rejected = [], []
    docs = {f["id"]: f for row in m2["observations"].values() for f in row["firings"] if f["text"]}
    seen = set()
    for req in requests if isinstance(requests, list) else []:
        source, stage = (req.get("source"), req.get("stage")) if isinstance(req, dict) else (None, None)
        if not isinstance(source, str) or not isinstance(stage, str) or stage not in m2["units"]:
            rejected.append({"request": req, "reason": "unknown_position"})
            continue
        if (source, stage) in seen:
            continue
        seen.add((source, stage))
        i = m2["units"][stage]["visible_through"]
        # Own returned observations are available only as evidence of arrival, not prior understanding.
        if source in docs and docs[source]["call"] <= i + int(m2["units"][stage]["kind"] == "tool"):
            doc = docs[source]
            reads.append({"source": source, "stage": stage, "text": doc["text"],
                          "timing": "own_return_arrival_only" if doc["call"] > i else "history"})
        elif source in m2["units"] and m2["units"][source]["visible_through"] <= i:
            reads.append({"source": source, "stage": stage, "text": m2["units"][source]["text"]})
        else:
            rejected.append({"request": req, "reason": "unknown_source_or_not_available_at_position"})
    return reads, rejected


def m3_messages(m2, follow_up=None):
    packet = m3_packet(m2)
    if follow_up is not None:
        packet["lookup_result"] = follow_up
        packet["instruction"] = "使用已提供的回查，输出最终事件与状态。无法核验之处明确标为无法确定。"
    return [{"role": "system", "content": PROMPTS["m3"]["system"]},
            {"role": "user", "content": json.dumps(packet, ensure_ascii=False, separators=(",", ":"))}]


def run_m3(root, urls, ledgers):
    first_jobs = [("m3", ps, tid, "first", m3_messages(m2)) for (tid, ps), m2 in ledgers.items()]
    first = batch(root, urls, first_jobs, "M3_FIRST")
    further, selected, preliminary = [], {}, {}
    for x in first:
        key = x["trajectory"], x["pass"]
        preliminary[key] = x["parsed"] or {}
        reads, rejected = select_sources(ledgers[key], preliminary[key].get("lookups"))
        selected[key] = {"reads": reads, "rejected": rejected}
        if reads or rejected:
            tid, ps = key
            further.append(("m3", ps, tid, "follow_up", m3_messages(ledgers[key], selected[key])))
    follow = {(x["trajectory"], x["pass"]): x["parsed"] or {} for x in
              batch(root, urls, further, "M3_LOOKUP")} if further else {}
    for key, m2 in ledgers.items():
        tid, ps = key
        write(root / "M3" / ps / tid / "EVENTS.json", {
            "audit": check_m3(m2, follow.get(key, preliminary[key])),
            "lookups": selected[key],
        })

def verify(root, input_dir, needs_dir, manifest_path):
    frozen = read(root / "FREEZE.json")
    for rel, expected in frozen["source_files"].items():
        if digest(ROOT / rel) != expected:
            raise ValueError(f"Code or prompt fingerprint mismatch: {rel}")
    for tid, info in frozen["inputs"].items():
        if digest(input_dir / (tid + ".md")) != info["trajectory"] or \
                digest(needs_dir / (tid + ".json")) != info["needs"]:
            raise ValueError(f"Input fingerprint mismatch: {tid}")
    if digest(manifest_path) != frozen["manifest_sha256"]:
        raise ValueError("Manifest fingerprint mismatch")
    manifest = read(manifest_path)
    if manifest["test_payloads_opened"] is not False or any(manifest["overlap"].values()):
        raise ValueError("Frozen diagnostic manifest has unresolved overlap")
    return manifest, list(frozen["inputs"])


def wait_for_service(root):
    path = root / "runtime" / "READY_MODELS_NARR48.json"
    for _ in range(150):
        if path.is_file():
            info = read(path)
            if info["job"] != "207439" or not info["enable_thinking"] or info["tp"] != 2:
                raise ValueError("Unexpected service configuration")
            addresses = [x["url"].removesuffix("/v1") for x in info["replicas"]]
            assert len(addresses) == 2 and all(a.startswith("http://127.0.0.1:") for a in addresses)
            return addresses
        sleep(4)
    raise TimeoutError("Two Qwen replicas did not become ready")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("preflight", "pilot"))
    for key in ("root", "input_dir", "needs_dir", "manifest"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    manifest, tids = verify(a.root, a.input_dir, a.needs_dir, a.manifest)
    sources, jobs = input_jobs(a.input_dir, a.needs_dir, manifest, tids)
    counts = Counter(j[0] for j in jobs)
    if a.phase == "preflight":
        write(a.root / "PLAN.json", {"requests": dict(counts), "trajectories": tids,
              "tool_rows": {tid: len(sources[tid][0]["stages"]) for tid in tids},
              "model": MODEL, "context": CONTEXT, "parallel": PARALLEL, "native_m1_logs": False})
        print(dict(counts), flush=True)
        return
    urls = wait_for_service(a.root)
    responses = batch(a.root, urls, jobs, "M2")
    ledgers = assemble(a.root, sources, responses)
    if any(x["parsed"] is None for x in responses):
        write(a.root / "DONE.json", {"M2": "incomplete", "M3": "not_started"})
        return
    run_m3(a.root, urls, ledgers)
    write(a.root / "DONE.json", {"M2": "pilot_executed", "M3": "pilot_executed",
                                 "quality_review": "pending", "independent_validation": "not_started"})


if __name__ == "__main__":
    main()
