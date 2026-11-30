"""Collect the seven frozen Judge prompt variants, without ledger evaluation."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic

from v14_runner import dump, endpoints, make_wire, read, request_body, save, write


IDS = tuple(f"{q}__rep1" for q in "205 18 853 270 301 183 405 202 342 1122".split())
ARMS = ("T1", "T2", "T3a", "T3b", "T4", "P1", "P2")
TURN_FIELDS = ("type", "object", "condition", "reason", "quote", "handling")
ARRAYS = {
    "T1": {"turns": TURN_FIELDS}, "T2": {"turns": (*TURN_FIELDS, "basis")},
    "T3a": {"objects": ("object", "change", "condition", "reason", "basis", "quote")},
    "T3b": {"conflicts": ("condition", "quote", "handling")},
    "T4": {"newly_satisfied": ("object", "condition", "basis", "quote"),
           "newly_failed": ("object", "condition", "quote", "handling"),
           "dropped": ("object", "reason", "quote")},
    "P1": {"premises": ("quote", "question_phrase")},
    "P2": {"narrowing": ("word", "question_phrase", "source", "quote")},
}


def payloads(q1, q3, evidence):
    question = {"题目原文": q1["题目原文"]}
    conditions = {"条件清单": q1["条件清单"]}
    query = {"本次查询": q1["本次查询"]}
    before = {"查询前的思考": q1["调用前思考"]}
    after = {"事实清单": [{"id": ev["key"], "about": ev["about"], "fact": ev["fact"],
                           "conditions": ev["conditions"], "strength": ev["strength"]} for ev in evidence],
             "读完返回后的思考": q3["下一轮思考"]}
    if "正式答案" in q3:
        after["正式答案"] = q3["正式答案"]
    combined = question | conditions | query | before | after
    return {"T1": combined, "T2": combined, "T3a": conditions | before | after,
            "T3b": question | conditions | after, "T4": combined,
            "P1": question | conditions | before | query, "P2": question | before | query}


def valid_shape(arm, value):
    if not isinstance(value, dict):
        return False
    for key, fields in ARRAYS[arm].items():
        items = value.get(key)
        if not isinstance(items, list) or any(
            not isinstance(item, dict) or any(not isinstance(item.get(field), str) for field in fields)
            for item in items
        ):
            return False
    bets = ("before_bet", "after_bet") if arm == "T4" else ("believed",) if arm in ("T1", "T2", "T3b") else ()
    if any(key not in value or (value[key] is not None and not isinstance(value[key], str)) for key in bets):
        return False
    return arm != "T4" or isinstance(value.get("new_direction"), str)


def request_arm(path, arm, step, prompt, body, client):
    wire = make_wire(prompt, body)
    if path.is_file():
        row = read(path)
        assert row["step"] == step and all(a["request"] == wire for a in row["receipts"])
        return row
    first = client.complete(wire)
    receipts = [first]
    if first["finish_reason"] == "length":
        receipts.append(client.complete(wire))
    initial = receipts[-1]
    parsed = initial["parsed"]
    passed = initial["finish_reason"] != "length" and not initial["error"] and valid_shape(arm, parsed)
    row = dict(step=step, user_content=wire["messages"][1]["content"], parsed=parsed, passed=passed, receipts=receipts)
    save(path, row)
    return row


def sources(manifest, state):
    output = {}
    assert set(manifest) == set(IDS)
    for tid in IDS:
        data = (state / tid / "a.jsonl").read_bytes()
        assert sha256(data).hexdigest() == manifest[tid]
        rows = [json.loads(line) for line in data.splitlines()]
        assert [r["step"] for r in rows] == list(range(1, len(rows) + 1))
        planned = []
        for offset, row in enumerate(rows, 1):
            q1, q3 = request_body(row, "Q1"), request_body(row, "Q3")
            assert ("正式答案" in q3) == (offset == len(rows))
            planned.append(payloads(q1, q3, row["record"]["evidence"]))
        output[tid] = planned
    assert sum(map(len, output.values())) == 106
    return output


def tally(count, row):
    count.update(rows=1, calls=len(row["receipts"]), unjudged=int(not row["passed"]),
                 truncated=sum(r["finish_reason"] == "length" for r in row["receipts"]))


def main(control, work, state, service, job):
    manifest = read(work / "INPUTS.json")
    assert manifest["training_only_count"] == len(IDS)
    planned = sources(manifest["v134_a_state_sha256"], state)
    prompts = {arm: (control / f"arm_{arm}.txt").read_bytes().decode("utf-8") for arm in ARMS}
    clients = endpoints(service, job)
    count = {arm: Counter() for arm in ARMS}
    rows = {(arm, tid, variant): [None] * len(planned[tid]) for arm in ARMS for tid in IDS for variant in "ab"}
    start = monotonic()
    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        futures = {}
        for tid, steps in planned.items():
            for step, plans in enumerate(steps, 1):
                for arm in ARMS:
                    server = (len(futures) // 2) % len(pools)
                    for variant in "ab":
                        path = work / "receipts" / arm / tid / variant / f"{step:03}.json"
                        future = pools[server].submit(request_arm, path, arm, step, prompts[arm], plans[arm],
                                                      clients[server])
                        futures[future] = arm, tid, variant, step
        for done, future in enumerate(as_completed(futures), 1):
            arm, tid, variant, step = futures[future]
            row = future.result()
            rows[arm, tid, variant][step - 1] = row
            tally(count[arm], row)
            if done == 1 or done % 50 == 0 or done == len(futures):
                progress = {"done": done, "total": len(futures), "seconds": round(monotonic() - start, 2),
                            "calls": sum(c["calls"] for c in count.values()),
                            "truncated": sum(c["truncated"] for c in count.values()),
                            "unjudged": sum(c["unjudged"] for c in count.values())}
                save(work / "PROGRESS.json", progress)
                print(dump(progress), flush=True)
    seconds = monotonic() - start
    for (arm, tid, variant), replies in rows.items():
        path = work / "results_v142" / arm / tid / f"{variant}.jsonl"
        write(path, "".join(dump(row) + "\n" for row in replies))
    assert all(c["rows"] == 212 for c in count.values())
    summary = dict(stages=106, trajectories=10, arms=count, request_seconds=round(seconds, 2), service_job=job)
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:5]), sys.argv[5])
