"""CPU sidecar for the separate CW Judge timing pass. Logs contain counters only."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
import json
import os
import sys
import time

_lock = Lock()


def observe(judge, trace, task, log):
    """Call the frozen function once with its own retry loop, observing its returns."""
    if sys.getprofile() is not None:
        raise RuntimeError("Judge timing needs a worker without another profiler")
    parse_code = judge.__globals__["_parse_round_response"].__code__
    judge_code = judge.__code__
    record = dict(task=task, requests=0, parse_calls=0, parsed=0)

    def profile(frame, event, value):
        if event != "return":
            return
        if frame.f_code is parse_code and frame.f_back.f_code is judge_code:
            record["parse_calls"] += 1
            record["parsed"] += int(value is not None)
        elif frame.f_code is judge_code:
            record["requests"] = frame.f_locals["attempt"] + 1

    start = time.perf_counter()
    sys.setprofile(profile)
    try:
        result = judge(trace)
    finally:
        sys.setprofile(None)
    record["seconds"] = time.perf_counter() - start
    record["request_failed"] = record["requests"] - record["parse_calls"]
    record["parse_failed"] = record["parse_calls"] - record["parsed"]
    record["fallback_zero"] = 1 - record["parsed"]
    if record["fallback_zero"] and result != {"retrieval_reward":0,"thinking_reward":0,"reason":""}:
        raise ValueError("Unexpected fallback structure")
    with _lock, Path(log).open("a", encoding="utf-8") as out:
        out.write(json.dumps(record) + "\n")
    return result


def summarize(log, expected):
    keys = ("requests", "request_failed", "parse_failed", "fallback_zero", "parsed")
    counts = dict.fromkeys(keys, 0)
    seen = set()
    for line in Path(log).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if (r["task"] in seen or any(type(r[k]) != int or r[k] < 0 for k in keys)
            or r["requests"] != r["request_failed"] + r["parse_failed"] + r["parsed"]
            or r["parsed"] + r["fallback_zero"] != 1 or r["requests"] < 1):
            raise ValueError("Duplicate or inconsistent Judge log")
        seen.add(r["task"])
        for key in keys:
            counts[key] += r[key]
    if len(seen) != expected:
        raise ValueError(f"Missing or extra records: {len(seen)} vs {expected}")
    return dict(tasks=expected, **counts)


def run_batch(traces, log, workers):
    """Separate timing pass on the original CW prefix slices, in input order."""
    if not os.getenv("CW_JUDGE_URL", "").strip():
        raise ValueError("CW_JUDGE_URL is required")
    from verl.workers.reward_manager.llm_judge import llm_judge
    traces = list(traces)
    Path(log).touch(exist_ok=False)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda item: observe(llm_judge, item[1], str(item[0]), log),
                                enumerate(traces)))
    return results, summarize(log, len(traces))


if __name__ == "__main__":
    print(json.dumps(summarize(sys.argv[1], int(sys.argv[2])), indent=2))
