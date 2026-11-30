"""Verify trajectory coverage, quote provenance, and the gold field boundary."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from diagnose_v17 import ARMS, BCP, SAGE, cases, read, write
from isolated_v17 import FIXTURES, material
from ledger_v17 import GOLD_KEY, is_unknown, quoted, same
import json


def walk_keys(body):
    if isinstance(body, dict):
        yield from body
        for x in body.values():
            yield from walk_keys(x)
    if isinstance(body, list):
        for x in body:
            yield from walk_keys(x)


def verify(work):
    inputs, _, arms, _ = cases(work.parent, work)
    summary = read(work / "SUMMARY.json")
    requests, invariants = Counter(), Counter()
    for path in (work / "receipts").rglob("*.json"):
        receipt = read(path)
        kind = receipt["kind"]
        requests["logical"] += 1
        requests["actual"] += len(receipt["attempts"])
        requests["unjudged"] += receipt["error"] is not None
        for attempt in receipt["attempts"]:
            user = json.loads(attempt["request"]["messages"][1]["content"])
            keys = set(walk_keys(user))
            assert "answer_relation" not in keys and (GOLD_KEY in keys) == (kind == "DG"), path
            if kind == "DG":
                assert path.relative_to(work / "receipts").parts[0] == "V17DG", path
            requests["explicit_gold"] += GOLD_KEY in keys
    assert requests["actual"] == summary["calls"]
    assert summary["completed"] == {"V17D": 12, "V17DG": 8, "isolated": 12}
    expected = dict(T=230, Q=242, D=504, DG=268)
    for kind, total in expected.items():
        assert sum(x[kind].get("logical", 0) for x in summary["counts"].values()) == total, kind
    for arm, pack in arms.items():
        for q, variants in pack.items():
            assert q in ARMS[arm]
            for rows in variants.values():
                confirmed_before = []
                for row, step in zip(rows, inputs[q]["steps"], strict=True):
                    docs = {str(d["doc"]): d["text"] for d in step["docs"] if d["status"] == "新"}
                    for f in row["got"]:
                        assert quoted(f["quote"], docs[f["doc"]])
                        invariants["document_quotes"] += 1
                    thought = {s["id"]: s["text"] for s in step["after"] + (step.get("answer") or [])}
                    for change in row["state_changes"]:
                        if change["type"] == "确认":
                            invariants["verified_adoptions"] += 1
                            for fid in change["facts"]:
                                fact = next(f for f in row["got"] if f["id"] == fid)
                                reaction = row["verified_q"]["reactions"][fact["qid_fact_id"]]
                                assert reaction["reaction"] == "采纳" and quoted(reaction["quote"], thought[reaction["said_in"]])
                                assert {"id": change["condition"], "effect": "支持"} in fact["conditions"]
                    ledger = row["ledger_after"]
                    assert ledger["confirmed"][:len(confirmed_before)] == confirmed_before
                    confirmed_before = ledger["confirmed"]
                    assert ledger["bet"] is None or not is_unknown(ledger["bet"], as_bet=True)
                    assert not any(is_unknown(c["object"]) for c in ledger["candidates"])
                    seen = []
                    for f in row["unheeded"]:
                        assert not any(same(old, f["object"]) for old in seen)
                        seen.append(f["object"])
                        assert row["verified_q"]["reactions"][f["qid_fact_id"]]["reaction"] == "没提"
                        assert f["strength"] == "强"
                        invariants["verified_missed"] += 1
                    assert row["parsed"]["submission_conflicts"] == (ledger["conflicts"] if step.get("answer") else [])
                    invariants["checked_stage_rows"] += 1
    assert invariants["checked_stage_rows"] == 230
    for q, n in FIXTURES:
        material(inputs[q], q, n)
        for v in "ab":
            path = work / "results" / "isolated" / q / str(n) / f"{v}.json"
            row = read(path)
            assert row["qid"] == q and row["step"] == n
    prep = {
        "BCP_input": "chain-v16-20261126-four-arm/INPUTS_v16.internal.json",
        "SAGE_input": "chain-generality-v16-20261126/INPUTS_SAGE_v16.internal.json",
        "BCP_Claude": "chain-v15-20261126/IDEAL_CHAIN_LINES.internal.json",
    }
    input_hashes = {k: sha256((work.parent / p).read_bytes()).hexdigest() for k, p in prep.items()}
    assert input_hashes["BCP_input"] == "8041615689e897079f8f8c2b682b36a8b3e15ac61f947ffa8c5fe96ea04aa8bd"
    assert input_hashes["SAGE_input"] == "92c2f253b854a40732384abefabe9e144a5662cb8b939550dd3cd636a3f5816c"
    report = dict(verified=True, logical=dict(requests), invariants=dict(invariants), source_sha256=input_hashes)
    write(work / "VERIFIED.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    verify(Path(sys.argv[1]))

