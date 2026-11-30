"""Replay the v14 pipeline from the embedded receipts and check the archived state."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from v14_runner import (PHASES, PROMPT_NAMES, dump, open_archives, project, read, run_stage, save,
                        summarize)


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
state = ROOT / "results_v14" / "STATE"
source = read(ROOT / "SOURCES.internal.json")
summary = read(ROOT / "SUMMARY.internal.json")
assert source["train_only"] == summary["pairs"] == 44
assert summary["evidence_mode"] == "common-a"
original = open_archives(source["files"], CODEX / "chain-v134-scale-20261125/results_v134/STATE",
                         CODEX / "chain-v137-20261126/results_v137/STATE", "common-a")
expected = {state / tid / f"{variant}.jsonl" for tid in original for variant in "ab"}
assert expected == set(state.rglob("*.jsonl"))
prompts = {p: (ROOT / "reference" / name).read_bytes().decode("utf-8") for p, name in PROMPT_NAMES.items()}
counts = Counter()
extra = Counter()
rows = {}
durations = {phase: [] for phase in PHASES}
unjudged_reasons = Counter()


class SavedReplies:
    def __init__(self, receipts):
        calls = receipts["QP"] + receipts["QT"] + receipts["QM"] + receipts["Q5"]
        self.replies = [reply for call in calls for reply in call["attempts"]]
        self.cursor = 0

    def complete(self, request):
        reply = self.replies[self.cursor]
        self.cursor += 1
        assert reply["request"] == request
        return reply


with TemporaryDirectory() as temporary:
    for tid, stages in original.items():
        rows[tid] = {}
        for variant in "ab":
            real = [json.loads(line) for line in (state / tid / f"{variant}.jsonl").read_bytes().splitlines()]
            history, rebuilt = [], []
            for saved, stage in zip(real, stages, strict=True):
                item = stage[variant]
                history.extend(item[1]["evidence"])
                replies = SavedReplies(saved["record"]["v14"]["receipts"])
                for phase, calls in saved["record"]["v14"]["receipts"].items():
                    durations[phase].extend(attempt["elapsed_seconds"] for c in calls for attempt in c["attempts"])
                    unjudged_reasons.update(f"{phase} {call['error']}" for call in calls if call["error"])
                rejected_names = [turn["object"] for turn in saved["record"]["v14"]["turns"] if turn["type"] == "否定"]
                extra["same_object_multi_q5_steps"] += len(set(rejected_names)) < len(rejected_names)
                reproduced = run_stage(Path(temporary) / tid / variant / str(saved["step"]), item, history,
                                       prompts, replies)
                assert replies.cursor == len(replies.replies)
                assert {k: v for k, v in saved.items() if k != "derived_v14"} == reproduced
                counts.update(steps=1, exact_wire_requests=replies.cursor)
                rebuilt.append(reproduced)
            rows[tid][variant] = project(rebuilt, [s[variant] for s in stages])
            assert json.loads(dump(rows[tid][variant])) == real
            counts["state_files"] += 1
        for a, b in zip(*(rows[tid][v] for v in "ab"), strict=True):
            assert a["record"]["evidence"] == b["record"]["evidence"]
            va, vb = (r["record"]["v14"] for r in (a, b))
            left, right = (result["receipts"] for result in (va, vb))
            extra["q5_trigger_count_differs"] += len(left["Q5"]) != len(right["Q5"])
            extra["q5_only_one_pass_triggered"] += bool(left["Q5"]) != bool(right["Q5"])
            extra["q5_both_passes_triggered"] += bool(left["Q5"]) and bool(right["Q5"])
            for phase in ("QP", "QT", "QM"):
                assert [call["attempts"][0]["request"] for call in left[phase]] == [
                    call["attempts"][0]["request"] for call in right[phase]]
                if left[phase] and all(call["parsed"] is not None for call in left[phase] + right[phase]):
                    extra[f"{phase}_valid_pairs"] += 1
                    if phase == "QP":
                        extra["QP_same"] += bool(va["premises"]) == bool(vb["premises"])
                    elif phase == "QT":
                        extra["QT_same"] += (va["turns"], va["believed"]) == (vb["turns"], vb["believed"])
                    else:
                        extra["QM_same"] += set(va["ignored"]) == set(vb["ignored"])
assert counts["steps"] == 1038 and counts["state_files"] == 88
assert all(summary[key] == value for key, value in json.loads(dump(summarize(rows))).items())
assert counts["exact_wire_requests"] == sum(
    summary["per_pass"][variant]["calls"][phase].get("requests", 0) for variant in "ab" for phase in PHASES)
result = dict(counts) | dict(extra) | {"exact_paired_qp_qt_qm": True, "same_a_evidence": True,
                                      "archived_fields_preserved": True, "metrics_rebuilt": True,
                                      "unjudged_reasons": dict(unjudged_reasons),
                                      "mean_request_seconds": {phase: mean(values) if values else None
                                                               for phase, values in durations.items()}}
save(ROOT / "VERIFIED.json", result)
print(dump(result))
