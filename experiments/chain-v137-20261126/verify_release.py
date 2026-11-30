"""Independently recheck the saved vote inputs, frozen fields and summaries."""
from collections import Counter
import json
from pathlib import Path

import data_v135
from rerun_q1 import VARIANTS, collect, empty_metrics, load_baseline, project, vote_wire
from rerun_q2 import encode, ledger, read, save
from v133_rules import combine_votes


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results_v137"
summary = read(ROOT / "SUMMARY.internal.json")
roster = read(ROOT / "ROSTER.internal.json")
old_prompt = (ROOT / "reference/prompt_v134_Q1.txt").read_bytes().decode("utf-8")
prompt = (ROOT / "reference/prompt_v137_Q1.txt").read_bytes().decode("utf-8")
archives, inputs = load_baseline(Path(data_v135.STATE), roster, old_prompt)
totals = {variant: Counter() for variant in VARIANTS}
metrics = {phase: empty_metrics() for phase in ("v134", "v137")}
states = 0
for tid, meta in roster["cases"].items():
    rebuilt, pairs = {}, {}
    for variant in VARIANTS:
        old = archives[tid][variant]
        new = [json.loads(line) for line in (OUT / "STATE" / tid / f"{variant}.jsonl").read_bytes().splitlines()]
        for left, right, (body, known) in zip(old, new, inputs[tid], strict=True):
            assert left["step"] == right["step"]
            assert {k: v for k, v in left["calls"].items() if k != "Q1"} == {
                k: v for k, v in right["calls"].items() if k != "Q1"}
            changed = ("targets", "verdicts", "earlier_adopted")
            assert {k: v for k, v in left["record"].items() if k not in changed} == {
                k: v for k, v in right["record"].items() if k not in changed}
            assert right["record"]["verdicts"] == {} and right["record"]["earlier_adopted"] == []
            ballots = right["q1_votes"]["ballots"]
            assert [entry["number"] for entry in ballots] == [1, 2, 3]
            calls = [entry["call"] for entry in ballots]
            assert right["calls"]["Q1"] == calls[0]
            targets, votes = combine_votes(calls, body["题目原文"], known)
            assert targets == right["record"]["targets"] and votes == right["q1_votes"]
            for index, call in enumerate(calls):
                expected = vote_wire(body, prompt, index)
                attempts = call["attempts"]
                assert attempts and all(a["receipt"]["request"] == expected for a in attempts)
                totals[variant].update(votes=1, requests=len(attempts), reused=0,
                    truncated=sum(a["receipt"]["finish_reason"] == "length" for a in attempts),
                    unjudged=int(not call["passed"]),
                    transport_errors=sum(a["receipt"]["http_status"] != 200 for a in attempts))
        result, conds = project(new, inputs[tid], None, meta)
        assert json.loads(encode(result["steps"])) == [row["derived"] for row in new]
        assert (OUT / "CHAIN" / tid / f"{variant}.md").read_text(
            encoding="utf-8") == ledger.render(result["record"], result, f"{tid} · {variant}")
        rebuilt[variant], pairs[variant] = result, new
        states += 1
    collect(metrics["v137"], pairs, rebuilt, conds, meta)
    old = archives[tid]
    old_rebuilt = {variant: project(old[variant], inputs[tid], None, meta)[0] for variant in VARIANTS}
    collect(metrics["v134"], old, old_rebuilt, conds, meta)
assert states == 88 and len(archives) == 44
for variant in VARIANTS:
    observed = summary["call_counts"][variant]
    assert observed["votes"] == 1557
    assert all(totals[variant][key] == count for key, count in observed.items() if key != "reused")
assert metrics == summary["metrics"]
assert sum(count["votes"] for count in totals.values()) == summary["logical_votes"] == 3114
receipt = dict(pairs=44, state_files=states, chain_files=states, exact_vote_payloads=3114,
               exact_attempt_payloads=sum(count["requests"] for count in totals.values()),
               frozen_non_q1_and_evidence=True, paired_inputs_exact=True,
               vote_merges_rebuilt=True, derived_chain_and_statistics_recomputed=True)
save(ROOT / "VERIFIED.json", receipt)
print(json.dumps(receipt))
