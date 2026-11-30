"""Verify the replayed inputs and reconstruct the exported chains offline."""
from collections import Counter
from pathlib import Path
import json

import data_v135
from rerun_q2 import ROUTE_LABELS, VARIANTS, encode, ledger, read, rebuild, role_summary, save, wire


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results_v136"
summary = read(ROOT / "SUMMARY.internal.json")
roster = read(ROOT / "ROSTER.internal.json")["cases"]
prompt = (ROOT / "reference/prompt_v136_Q2.txt").read_bytes().decode("utf-8")
totals, states, exact_users, exact_attempts = Counter(), 0, 0, 0
fact_totals = {variant: Counter() for variant in VARIANTS}
roles, drops, routes_a, routes_both = (Counter() for _ in range(4))
retained = agreements = 0
both_conflicts = []
for tid, meta in roster.items():
    rebuilt = {}
    for variant in VARIANTS:
        original = (Path(data_v135.STATE) / tid / f"{variant}.jsonl").read_bytes()
        fresh = (OUT / "STATE" / tid / f"{variant}.jsonl").read_bytes()
        old = [json.loads(line) for line in original.splitlines()]
        new = [json.loads(line) for line in fresh.splitlines()]
        for left, right in zip(old, new, strict=True):
            assert left["step"] == right["step"] and left["q1_votes"] == right["q1_votes"]
            assert {k: v for k, v in left["calls"].items() if k != "Q2"} == {
                k: v for k, v in right["calls"].items() if k != "Q2"}
            preserved = ("evidence", "verdicts", "earlier_adopted")
            assert {k: v for k, v in left["record"].items() if k not in preserved} == {
                k: v for k, v in right["record"].items() if k not in preserved}
            assert right["record"]["verdicts"] == {} and right["record"]["earlier_adopted"] == []
            for a, b in zip(left["calls"]["Q2"], right["calls"]["Q2"], strict=True):
                expected, _ = wire(a, prompt)
                assert a["docid"] == b["docid"]
                attempts = b["attempts"]
                assert len(attempts) in (1, 2)
                assert (len(attempts) == 2) == (attempts[0]["receipt"]["finish_reason"] == "length")
                assert all(item["receipt"]["request"] == expected for item in attempts)
                exact_users += 1
                exact_attempts += len(attempts)
        result, conds, facts = rebuild(new, None, meta)
        rebuilt[variant] = result
        assert json.loads(encode(result["steps"])) == [row["derived"] for row in new]
        rendered = (OUT / "CHAIN" / tid / f"{variant}.md").read_text(encoding="utf-8")
        assert rendered == ledger.render(result["record"], result, f"{tid} · {variant}")
        fact_totals[variant].update(facts)
        totals[variant] += len(new)
        states += 1
    for a, b in zip(rebuilt["a"]["steps"], rebuilt["b"]["steps"], strict=True):
        agreements += a["tier"] == b["tier"]
        routes_a.update(a["route"])
        for label in ROUTE_LABELS:
            if label in a["route"] and label in b["route"]:
                routes_both[label] += 1
                if label == "知错不改":
                    both_conflicts.append({"trajectory_id": tid, "step": a["step"]})
    group_roles, count, gate_drops = role_summary(rebuilt["a"], rebuilt["b"], conds, meta)
    roles.update(group_roles)
    retained += count
    drops.update(gate_drops)
assert states == 88 and len(roster) == 44 and totals == {"a": 519, "b": 519}
assert exact_users == summary["logical_q2"] and exact_attempts == sum(
    v["requests"] for v in summary["call_counts"].values()
)
assert fact_totals == summary["fact_counts"]["v136"]
assert agreements == summary["tier_agreement"]["v136"]
assert routes_a == summary["route_a"]["v136"] and routes_both == summary["route_both"]["v136"]
assert both_conflicts == summary["knowing_error_both"]["v136"]
assert roles == summary["role_counts"]["v136"] and retained == summary["gated_route_events"]["v136"]
assert drops == summary["gate_drops"]["v136"]
verification = dict(pairs=len(roster), state_files=states, chain_files=states, stages=totals,
                    exact_user_payloads=exact_users, exact_attempt_payloads=exact_attempts,
                    unchanged_non_q2_calls=True, rebuilt_derived_and_chain=True, statistics_recomputed=True)
save(ROOT / "results/B_VERIFIED.json", verification)
print(json.dumps(verification))
