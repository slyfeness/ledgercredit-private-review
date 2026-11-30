"""Measure finished stages without waiting for the final STATE files."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median
import json
import sys

from build_speedup_report import METRIC, read


def main(work):
    snapshot_time = datetime.now(timezone.utc)
    area = work / "speedup"
    root = work / "results"
    pause = datetime.fromisoformat(read(area / "CUTOVER.json")["utc"])
    resumed = datetime.fromisoformat(read(area / "RESUME_START.json")["utc"])
    by_stage = defaultdict(list)
    for path in (root / "attempts").glob("*/*/*/*.json"):
        try:
            receipt = read(path)
        except (OSError, ValueError):
            continue
        start = datetime.fromisoformat(receipt["started_utc"])
        end = start + timedelta(seconds=receipt["elapsed_seconds"])
        if end <= snapshot_time:
            by_stage[path.parent].append((start, end))
    first = min(start for samples in by_stage.values() for start, _ in samples)
    completed = {"before": [], "after": [], "mixed": []}
    by_run = defaultdict(list)
    for path in by_stage:
        by_run[path.parent].append(path)
    state = root / "results_v134" / "STATE"
    for run, paths in by_run.items():
        tid, variant = run.parent.name, run.name
        finished = (state / tid / f"{variant}.jsonl").is_file()
        last_dir = max(paths)
        for path in paths:
            if path == last_dir and not finished:
                continue
            start = min(start for start, _ in by_stage[path])
            end = max(end for _, end in by_stage[path])
            key = "before" if end <= pause else "after" if start >= resumed else "mixed"
            completed[key].append((end - start).total_seconds())
    metrics = defaultdict(list)
    for line in (root / "qwen_server.log").read_text(encoding="utf-8").splitlines():
        found = METRIC.search(line)
        if not found:
            continue
        stamp, running, waiting, kv = found.groups()
        when = datetime.strptime(f"{first.year}-{stamp}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        phase = "before" if first <= when < pause else "after" if resumed <= when <= snapshot_time else None
        if phase:
            metrics[phase].append((int(running), int(waiting), float(kv)))
    values = {"utc": snapshot_time.isoformat(),
              "stages": {key: {"n": len(duration), "mean_seconds": mean(duration), "median_seconds": median(duration)}
                         for key, duration in completed.items() if duration},
              "server": {key: {"n": len(samples), "mean_running": mean(r[0] for r in samples),
                               "mean_waiting": mean(r[1] for r in samples), "mean_kv_pct": mean(r[2] for r in samples)}
                         for key, samples in metrics.items() if samples}}
    (area / "CURRENT_SPEED.json").write_text(json.dumps(values) + "\n", encoding="utf-8")
    print(json.dumps(values), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
