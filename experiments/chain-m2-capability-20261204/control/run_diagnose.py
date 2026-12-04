"""Run A/B/C and the predeclared, paired C/D format subset."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
from time import monotonic

import narr44 as shared
from narr48 import load_traj, WINDOWS, TIDS
from run_narr49 import CONTEXT, MODEL, digest, post, read, wait_for_service, write
from diagnose import parse_natural, parse_structured, payload_blocks, read_view, reconstruct


SOURCE = Path(__file__).resolve().parent
PROMPTS = read(SOURCE / "DIAGNOSTIC_PROMPTS.json")
PASSES = ("p1", "p2")
PARALLEL = 24
MIN_ROOM = 20000
SETTINGS = {"chat_template_kwargs": {"enable_thinking": True}}
ARMS = {"A": ("combined",), "B": ("combined",), "C": ("evidence", "cognition"),
        "D": ("evidence", "cognition")}
D_WINDOWS = {"new20c_13": (1, 5), "new20c_18": (1, 6), "new20c_19": (4, 8)}


def system_prompt(arm, lane):
    if arm in ("A", "B"):
        return PROMPTS["AB"]
    suffix = PROMPTS["D_FORMAT"][lane] if arm == "D" else PROMPTS["C_FORMAT"][lane]
    return PROMPTS["C_SYSTEM"][lane] + "\n\n" + suffix


def make_jobs(inputs, stage):
    arms = ("A", "B", "C") if stage == "ABC" else ("D",)
    for arm in arms:
        for tid, (trace, needs, stop) in inputs.items():
            n = len(trace["stages"])
            windows = [(1, n)] if arm == "A" else [D_WINDOWS[tid]] if arm == "D" else WINDOWS[tid]
            for first, last in windows:
                for lane in ARMS[arm]:
                    blocks = payload_blocks(trace, stop, first, last, lane)
                    content = {"原始问题": trace["question"], "冻结需求": needs, "轨迹记录": blocks}
                    if last == n and lane != "evidence":
                        content["终止"] = {"原因": stop, "已提交": trace["final"]["submitted"]}
                    user = json.dumps(content, ensure_ascii=False, indent=1)
                    for pass_id in PASSES:
                        yield {"arm": arm, "tid": tid, "pass": pass_id, "first": first, "last": last,
                               "lane": lane, "blocks": blocks, "messages": [
                                   {"role": "system", "content": system_prompt(arm, lane)},
                                   {"role": "user", "content": user}]}


def strict_json(content):
    try:
        result = json.loads(content)
    except (TypeError, ValueError):
        return None
    return result if isinstance(result, dict) and isinstance(result.get("records"), list) else None


def execute(root, endpoints, i, item):
    arm, ps, tid, lane = (item[k] for k in ("arm", "pass", "tid", "lane"))
    window = f"w{item['first']:02}-{item['last']:02}"
    path = root / "RAW" / arm / ps / tid / f"{window}-{lane}.json"
    if path.exists():
        raise ValueError(f"Existing request receipt: {path.name}")
    messages = item["messages"]
    url = endpoints[i % len(endpoints)]
    start = monotonic()
    measured = post(url, "/tokenize", {"model": MODEL, "messages": messages,
                                     "add_generation_prompt": True, **SETTINGS})["count"]
    budget = CONTEXT-measured
    meta = {k: v for k, v in item.items() if k != "blocks"}
    rec = {**meta, "input_tokens": measured, "max_tokens": budget, "attempts": [],
           "status": "insufficient_context" if budget < MIN_ROOM else "not_started"}
    if budget < MIN_ROOM:
        rec["elapsed"] = monotonic()-start
        write(path, rec)
        return rec
    request = {"model": MODEL, "messages": messages, "temperature": .6, "top_p": .95,
               "max_tokens": budget, "cache_salt": f"diagnose-m2-{arm}-{ps}-{tid}-{window}-{lane}",
               **SETTINGS}
    rec["request"] = request
    for attempt in range(2 if arm == "D" else 1):
        began = monotonic()
        response = post(url, "/v1/chat/completions", request)
        choice = response["choices"][0]
        content = choice["message"].get("content") or ""
        reason = choice["finish_reason"]
        parsed = strict_json(content) if arm == "D" else parse_natural(content)
        rec["attempts"].append({"attempt": attempt + 1, "elapsed": monotonic()-began, "response": response,
                                "finish_reason": reason, "parse_ok": bool(parsed)})
        rec["elapsed"] = monotonic()-start
        rec["status"] = "truncated" if reason == "length" else "valid" if parsed else "unparsed"
        rec["records"] = parse_structured(parsed, lane) if arm == "D" and parsed else (
            parsed if arm != "D" else [])
        write(path, rec)
        if rec["status"] in ("valid", "truncated"):
            break
    return rec


def run_stage(root, endpoints, jobs, label, inputs):
    start = monotonic()
    outputs = defaultdict(list)
    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        mapping = {pool.submit(execute, root, endpoints, i, item):item for i,item in enumerate(jobs)}
        for i, future in enumerate(as_completed(mapping), 1):
            item = mapping[future]
            got = future.result()
            key = tuple(item[k] for k in ("arm", "pass", "tid"))
            outputs[key].append((item["blocks"], got.get("records", [])))
            print(label, f"{i}/{len(mapping)}", *key, item["first"], item["lane"], got["status"], flush=True)
    write(root / f"{label}_TIMING.json", {"logical_requests": len(jobs), "wall_seconds": monotonic()-start})
    for (arm, ps, tid), result in outputs.items():
        trace, needs, stop = inputs[tid]
        result.sort(key=lambda t: (t[0][0]["id"] if t[0] else "", t[0][0]["kind"] if t[0] else ""))
        ledger = reconstruct(trace, needs, stop, result)
        ledger["coverage"] = "paired_window_only" if arm == "D" else "all_windows_planned"
        dest = root / "OUT" / arm / ps / tid
        write(dest / "LEDGER.json", ledger)
        (dest / "CHAIN.md").write_text(read_view(ledger), encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("preflight", "run"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    root = args.root
    frozen = read(root / "FREEZE.json")
    for name, fingerprint in frozen["sha256"].items():
        if digest(root / name) != fingerprint:
            raise ValueError(f"Input or code fingerprint mismatch: {name}")
    manifest = read(root / "manifest.json")
    if manifest["test_payloads_opened"] is not False or any(manifest["overlap"].values()):
        raise ValueError("Unexpected input split manifest")
    inputs = {tid: (load_traj(root / "inputs", tid), shared.load_needs(root / "needs" / (tid+".json")),
                    manifest["roster"][tid]["stop"]) for tid in TIDS}
    abc, paired = (list(make_jobs(inputs, group)) for group in ("ABC", "D"))
    key = lambda x: tuple(x[k] for k in ("tid","pass","first","last","lane"))
    c_messages = {key(j): j["messages"][1] for j in abc if j["arm"] == "C"}
    assert all(c_messages[key(j)] == j["messages"][1] for j in paired)
    assert len(abc) == 72 and len(paired) == 12
    if args.phase == "preflight":
        write(root / "PLAN.json", {"requests": dict(Counter(j["arm"] for j in abc+paired)),
                                  "min_available_output_tokens": MIN_ROOM, "parallel": PARALLEL,
                                  "d_windows": D_WINDOWS, "c_d_identical_inputs": True})
        print("M2 requests planned: 72 A/B/C + 12 paired D", flush=True)
        return
    endpoints = wait_for_service(root)
    run_stage(root, endpoints, abc, "ABC", inputs)
    run_stage(root, endpoints, paired, "D", inputs)
    write(root / "DONE.json", {"M2": "complete", "M3_calls": 0, "additional_trajectories": 0})


if __name__ == "__main__":
    main()
