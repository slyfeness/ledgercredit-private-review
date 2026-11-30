"""Replay immutable STATE receipts without a live Judge."""
from concurrent.futures import ThreadPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
from threading import Lock
import json
import sys

from v134_input import load
from v134_pair import calls_of, dump, execute


spec = spec_from_file_location("speedup_replay_judge", Path(__file__).with_name("replay_judge.py"))
replay_module = module_from_spec(spec)
sys.modules[spec.name] = replay_module
spec.loader.exec_module(replay_module)


def main(control, frozen, archive, work):
    prompts, old, new, meta, hashes = load(control, frozen)
    cases = old + new
    repeat = set(Random(20261126).sample([c["trajectory_id"] for c in cases], 10))
    counts = {"a": 0, "b": 0, "stages": 0, "requests": 0, "missing": 0,
              "record_differences": 0, "derived_differences": 0}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for case in cases:
            tid = case["trajectory_id"]
            for variant in ("a", "b") if tid in repeat else ("a",):
                source = archive / "results_v134" / "STATE" / tid / f"{variant}.jsonl"
                expected = [json.loads(line) for line in source.read_bytes().splitlines()]
                receipts = [a["receipt"] for row in expected for _, call in calls_of(row) for a in call["attempts"]]
                client = replay_module.ReplayJudgeClient(receipts)
                lock = Lock()

                def send(*args, **kwargs):
                    with lock:
                        return client(*args, **kwargs)

                try:
                    actual = execute(work, case, meta[case["query_id"]], variant,
                                     "http://unused.invalid/v1", prompts, send, pool,
                                     overlap_within_step=True)
                except replay_module.ReplayMissError:
                    counts["missing"] += len(client.missing_requests)
                    raise
                assert client.requests == len(receipts) and client.online_requests == 0
                assert len(expected) == len(actual)
                for before, after in zip(expected, actual, strict=True):
                    for field in ("record", "derived"):
                        counts[f"{field}_differences"] += before[field] != json.loads(dump(after[field]))
                counts[variant] += 1
                counts["stages"] += len(expected)
                counts["requests"] += client.requests
                counts["missing"] += len(client.missing_requests)
    assert (counts["a"], counts["b"]) == (44, 10)
    result = {**counts, "b_selection_seed": 20261126, "frozen_hashes": hashes}
    (work / "REPLAY_RECEIPT.json").write_text(json.dumps(result) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)
    assert not (counts["missing"] or counts["record_differences"] or counts["derived_differences"])


if __name__ == "__main__":
    main(*(Path(p) for p in sys.argv[1:]))
