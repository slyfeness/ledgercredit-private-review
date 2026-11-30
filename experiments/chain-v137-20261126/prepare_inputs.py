"""Check the frozen columns and both pass inputs before contacting the service."""
from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import data_v135
from rerun_q1 import collect, empty_metrics, load_baseline, project, run_vote
from rerun_q2 import digest, read, save


ROOT = Path(__file__).resolve().parent
REF = ROOT / "reference"
CODEX = Path(os.environ["LEDGER_CODEX"])
source = Path(data_v135.STATE)
roster = read(CODEX / "chain-v136-20261126/ROSTER.internal.json")
training = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(training) == 664 and len(roster["cases"]) == 44
assert {meta["qid"] for meta in roster["cases"].values()} <= training
old, new = ((REF / f"prompt_v{version}_Q1.txt").read_bytes() for version in ("134", "137"))
roster.update(old_q1_prompt_sha256=digest(old), new_q1_prompt_sha256=digest(new))
archives, inputs = load_baseline(source, roster, old.decode("utf-8"))

baseline = empty_metrics()
for tid, meta in roster["cases"].items():
    rows = archives[tid]
    a, conds = project(rows["a"], inputs[tid], None, meta)
    b, _ = project(rows["b"], inputs[tid], None, meta)
    collect(baseline, rows, {"a": a, "b": b}, conds, meta)
assert baseline["stages"] == 519 and baseline["tier_equal"] == 420 and baseline["gated_route"] == 16


class Fake:
    def __init__(self):
        self.count = 0

    def complete(self, request):
        self.count += 1
        end = "length" if self.count == 2 else "stop"
        value = {} if self.count == 1 else {"targets": [{"object": "未知", "conditions": []}], "restrictions": []}
        return {"request": deepcopy(request), "finish_reason": end, "error": None, "parsed": value}


body, _ = next(iter(inputs.values()))[0]
with TemporaryDirectory() as path:
    fake = Fake()
    target = Path(path) / "test.json"
    result, fresh = run_vote(target, body, new.decode("utf-8"), 1, fake)
    assert result["passed"] and result["truncation_retry_count"] == 1 and fresh and fake.count == 3
    assert len({item["receipt"]["request"]["messages"][1]["content"] for item in result["attempts"]}) == 1
    again, fresh = run_vote(target, body, new.decode("utf-8"), 1, fake)
    assert again == result and not fresh and fake.count == 3
save(ROOT / "ROSTER.internal.json", roster)
save(ROOT / "PREFLIGHT.json", dict(train_only=44, paired_stages=519, logical_votes=3114,
                                 same_q1_inputs=True, identical_retry_fixture=True, baseline_metrics=baseline))
print("Verified 519 paired inputs, 3,114 logical votes and the exact-payload retry fixture.")
