"""Finish the frozen comparison from its persisted chain and reader receipts."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
import json
import shutil
import sys

import run_compare_overlap as overlap
import run_reader_test as reader


def validate_receipt(item, prompt, result):
    assert result["id"] == item["id"] and result["attempts"]
    errors, body = [], None
    for attempt in result["attempts"]:
        if attempt["kind"] != "truncation_retry":
            body = reader.request(prompt, item["user"], errors)
        assert body is not None
        assert attempt["request_sha256"] == reader.hash_bytes(reader.encode(body).encode("utf-8"))
        errors = attempt["errors"]
    last = result["attempts"][-1]
    assert result["passed"] == (not last["errors"])


def finish_reading(control, root, endpoint):
    prompts, inputs = reader.load_inputs(control, root)
    before = overlap.prefix_snapshot([endpoint])
    started = monotonic()
    files = {}
    reuse_count = 0
    new_requests = 0
    for variant in ("a", "b"):
        queue = [(mode, i, item) for mode in reader.MODES for i, item in enumerate(inputs[mode])]

        def run(task):
            mode, i, item = task
            path = root / "receipts" / variant / mode / f"{i:03}.json"
            if path.is_file():
                previous = json.loads(path.read_bytes())
                validate_receipt(item, prompts[mode], previous)
                return mode, previous, True
            result = reader.execute(item, prompts[mode], endpoint)
            reader.write(path, reader.encode(result) + "\n")
            return mode, result, False

        data = {mode: [] for mode in reader.MODES}
        with ThreadPoolExecutor(max_workers=48) as pool:
            for mode, result, reused in pool.map(run, queue):
                data[mode].append(result)
                reuse_count += reused
                if not reused:
                    new_requests += len(result["attempts"])
        for mode, rows in data.items():
            files[(mode, variant)] = rows
            reader.write(root / "results" / f"{mode}_{variant}.jsonl",
                         "".join(reader.encode(row) + "\n" for row in rows))
    stats = reader.totals(files)
    cache = overlap.prefix_delta(before, overlap.prefix_snapshot([endpoint]))
    assert sum(stat["cases"] for stat in stats.values()) == 308
    run = {"stats": stats, "prefix_cache": cache, "model_requests": sum(r["requests"] for r in stats.values()),
           "seconds": round(monotonic() - started, 2), "reused_cases": reuse_count,
           "new_requests": new_requests,
           "seconds_scope": "continuation session"}
    reader.write(root / "REPORT.md", reader.render_report(stats, cache))
    reader.write(root / "RUN_RECEIPT.json", reader.encode(run) + "\n")
    print(json.dumps({"reader_cases": 308, "reused_cases": reuse_count, "seconds": run["seconds"]}), flush=True)


def main(control, frozen, prior, reader_control, reader_input, work, endpoint):
    addr = urlsplit(endpoint)
    assert (addr.scheme, addr.hostname, addr.path) == ("http", "127.0.0.1", "/v1")
    if not (work / "CHAIN_RECEIPT.json").is_file():
        overlap.chain(control, prior, frozen, work, [endpoint])
    reader.WIRE = {**reader.WIRE, "model": overlap.MODEL}
    reader_work = work / "reader_run"
    reader_work.mkdir(exist_ok=True)
    link = reader_work / "inputs"
    if not link.exists():
        link.symlink_to(reader_input / "inputs", target_is_directory=True)
    assert link.resolve() == (reader_input / "inputs").resolve()
    if not (reader_work / "RUN_RECEIPT.json").is_file():
        finish_reading(reader_control, reader_work, endpoint)
    destination = work / "reader_qwen"
    if not destination.is_dir():
        shutil.move(reader_work / "results", destination)
    assert sum(len(overlap.rows(path)) for path in destination.glob("*.jsonl")) == 308
    overlap.atomic(work / "COMPARE_RECEIPT.json", overlap.dump(
        {"complete": True, "chain_cases": 6, "reader_cases": 308, "model": overlap.MODEL}) + "\n")


if __name__ == "__main__":
    main(*(Path(p) for p in sys.argv[1:-1]), sys.argv[-1])
