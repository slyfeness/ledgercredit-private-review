"""Measure one Stage with a fixed-delay Judge. No model I/O."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import json
import sys

from v134_pair import execute


def case_data():
    case = {"query_id": "synthetic", "trajectory_id": "synthetic__rep1", "group": "C",
            "conditions": [{"id": "A", "text": "Find the item"}],
            "steps": [{"step": 1, "before": [{"id": "b1", "text": "Candidate Alpha might fit."}],
                       "queries": ["synthetic lookup"], "after": [{"id": "a1", "text": "Candidate Alpha fits."}],
                       "after_marker": "", "final_sentences": [{"id": "f1", "text": "Candidate Alpha"}],
                       "new_docs": 1, "old_docs": 0, "strict": [],
                       "returns": [{"fed_to_model": True, "returned": [
                           {"docid": "d1", "title": "Synthetic document",
                            "sentences": [{"id": "d1s1", "text": "Candidate Alpha fits."}]}]}]}]}
    meta = {"question": "Find a synthetic item", "answer_type": "item",
            "gold": "Candidate Alpha", "t_belief": None}
    return case, meta, {f"Q{i}": f"synthetic Q{i}" for i in range(1, 6)}


def run(work, candidates, overlap):
    case, meta, prompts = case_data()
    outputs = {"Q1": {"targets": [{"object": "Candidate Alpha", "conditions": ["A"]}], "restrictions": []},
               "Q2": {"facts": [{"about": "Candidate Alpha", "fact": "fits", "ids": ["d1s1"], "condition": "A",
                                "effect": "满足", "explicit": "是", "broad": "否"}]},
               "Q3": {"verdicts": {"E1@1": "用了"}, "claims": []},
               "Q4": {"answer": "Candidate Alpha", "linked": [],
                      "dropped": [{"object": f"Ghost Entity {i}", "reason": "not suitable"}
                                  for i in range(1, candidates + 1)]},
               "Q5": {"basis": "题外", "basis_conditions": [], "valid": "不成立"}}
    events = []

    def judge(folder, key, prompt, payload, cfg, max_retries):
        phase = key.partition("-")[0].partition(".")[0]
        started = monotonic()
        sleep(1)
        events.append((key, started, monotonic()))
        value = outputs[phase]
        return value, None, [{"parsed": value, "finish_reason": "stop", "error": None}]

    with ThreadPoolExecutor(max_workers=8) as pool:
        started = monotonic()
        rows = execute(work, case, meta, "a", "http://unused.invalid/v1", prompts, judge,
                       pool, overlap_within_step=overlap)
        elapsed = monotonic() - started
    assert len(events) == 6 + candidates
    assert not rows[0]["未判"] and len(rows[0]["calls"]["Q5"]) == candidates
    event_map = {row[0]: row[1:] for row in events}
    if overlap:
        assert all(event_map["Q4.try1"][0] < event_map[tag][1]
                   for tag in ("Q1.try1", "Q1-vote2.try1", "Q1-vote3.try1"))
        assert all(event_map[f"Q5-{i}.try1"][0] < event_map["Q3.try1"][1]
                   for i in range(1, candidates + 1))
    return elapsed, rows


def main(work):
    result = []
    with TemporaryDirectory(prefix="synthetic-", dir=work) as temporary:
        for q5_count in (1, 3):
            measured = {"sequential": [], "overlap": []}
            for rep in range(3):
                baseline, before = run(Path(temporary), q5_count, False)
                improved, after = run(Path(temporary), q5_count, True)
                assert before == after
                measured["sequential"].append(round(baseline, 3))
                measured["overlap"].append(round(improved, 3))
            result.append({"q5": q5_count, "samples": measured,
                           "means": {name: round(mean(values), 3) for name, values in measured.items()}})
    receipt = {"request_delay_seconds": 1, "results": result}
    (work / "SIMULATION_RECEIPT.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
