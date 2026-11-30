"""Summarize completed request receipts while the comparison runs."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
import json
import re
import sys


def main(work, out):
    started = datetime.now(timezone.utc)
    root = work / "results"
    samples = defaultdict(list)
    stages = set()
    bad = 0
    for path in sorted((root / "attempts").glob("*/*/*/*.json")):
        phase = path.name.split(".", 1)[0].split("-", 1)[0]
        try:
            data = json.loads(path.read_bytes())
        except (OSError, ValueError):
            bad += 1
            continue
        samples[phase].append(data)
        if phase == "Q4":
            stages.add(path.parent)
    summary = {}
    for phase, rows in sorted(samples.items()):
        errors = Counter(row["error"] for row in rows if row.get("error"))
        tokens = [row["output_tokens"] for row in rows if row.get("output_tokens") is not None]
        seconds = [row["elapsed_seconds"] for row in rows if row["http_status"] == 200]
        summary[phase] = {"requests": len(rows), "http_200": len(seconds), "errors": errors,
                          "length": sum(row["finish_reason"] == "length" for row in rows),
                          "mean_output_tokens": round(mean(tokens), 1) if tokens else None,
                          "median_seconds": round(median(seconds), 1) if seconds else None}
    pattern = re.compile(
        r"Avg prompt throughput: ([\d.]+) tokens/s, Avg generation throughput: ([\d.]+) tokens/s, "
        r"Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%"
    )
    log_rows = pattern.findall((root / "qwen_server.log").read_text(encoding="utf-8", errors="replace"))[-60:]
    metrics = [tuple(float(x) for x in row) for row in log_rows]
    tail = {"samples": len(metrics), "median_prompt_tokens_per_s": median(row[0] for row in metrics),
            "median_generation_tokens_per_s": median(row[1] for row in metrics),
            "median_running": median(row[2] for row in metrics),
            "max_waiting": int(max(row[3] for row in metrics)),
            "max_kv_pct": max(row[4] for row in metrics)}
    smoke = json.loads((root / "SMOKE.json").read_bytes())
    result = {"as_of_utc": started.isoformat(), "model": "Qwen3.5-397B-A17B-GPTQ-Int4",
              "step": "198830.118", "stage_has_q4_receipt": len(stages), "stages_total": 142,
              "chain_passes_finished": sum(line.startswith("chain ") for line in
                                           (work / "compare_run.log").read_text().splitlines()),
              "bad_files": bad, "attempts": summary, "recent_vllm_metrics": tail,
              "smoke": {"q2": smoke["q2"], "q4": smoke["q4"],
                        "truncated": sum(a["finish_reason"] == "length"
                                         for case in smoke["cases"] for a in case["attempts"])},
              "reader_complete": (root / "reader_run" / "RUN_RECEIPT.json").is_file(),
              "restore_complete": (work / "restored_oss" / "RESTORE_SMOKE.json").is_file()}
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
