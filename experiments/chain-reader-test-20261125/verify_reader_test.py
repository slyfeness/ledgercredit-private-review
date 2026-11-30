"""Check the stored wire payloads and deliverables without model requests."""
from pathlib import Path
import json
import sys

from run_reader_test import MODES, encode, execute, hash_bytes, load_inputs, render_report, totals, write


def without_timing(row):
    return {**row, "attempts": [{k: v for k, v in a.items() if k != "elapsed_seconds"}
                                for a in row["attempts"]]}


def verify(control, work):
    prompts, inputs = load_inputs(control, work)
    files, hashes = {}, {}
    for mode in MODES:
        for variant in ("a", "b"):
            name = f"results/{mode}_{variant}.jsonl"
            raw = (work / name).read_bytes()
            hashes[name] = hash_bytes(raw)
            rows = [json.loads(line) for line in raw.splitlines()]
            assert [row["id"] for row in rows] == [item["id"] for item in inputs[mode]]
            for item, row in zip(inputs[mode], rows, strict=True):
                saved = iter(row["attempts"])

                def read_saved(_url, payload):
                    attempt = next(saved)
                    assert attempt["request_sha256"] == hash_bytes(encode(payload).encode("utf-8"))
                    assert payload["messages"][1] == {"role": "user", "content": item["user"]}
                    if attempt["http_status"] is None:
                        from http.client import HTTPException
                        tag = attempt["errors"][0].removeprefix("请求失败（").removesuffix("）")
                        error_type = type(tag, (HTTPException,), {})
                        raise error_type()
                    return attempt["http_status"], attempt["raw_response"]

                replayed = execute(item, prompts[mode], "saved", send=read_saved)
                assert next(saved, None) is None
                assert without_timing(replayed) == without_timing(row), row["id"]
            files[mode, variant] = rows
    run = json.loads((work / "RUN_RECEIPT.json").read_bytes())
    stats = totals(files)
    assert run["stats"] == stats
    assert sum(x["cases"] for x in stats.values()) == 308
    requests = sum(x["requests"] for x in stats.values())
    assert run["model_requests"] == requests
    raw_report = (work / "REPORT.md").read_bytes()
    assert raw_report == render_report(stats, run["prefix_cache"]).encode("utf-8")
    hashes["REPORT.md"] = hash_bytes(raw_report)
    write(work / "VERIFIED.json", encode({"requests": requests, "files": hashes}) + "\n")
    print(f"Verified {len(hashes)} deliverables and {requests} requests", flush=True)


if __name__ == "__main__":
    verify(*(Path(arg) for arg in sys.argv[1:]))
