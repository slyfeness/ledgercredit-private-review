"""Rerun only Q1 on two independent passes with the same three-field input."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from copy import deepcopy
import json
from pathlib import Path
import re
import sys
from time import monotonic

from rerun_q2 import (
    FIXED_WIRE, VARIANTS, ROUTE_LABELS, digest, encode, end_points, ledger,
    read, rebuild, request_body, role_summary, save, write,
)
from v113_runner import WIRE
from v12_rules import validate_q1
from v131_checked import checked
from v133_rules import Q1_CONFIGS, combine_votes
from v134_pair import calls_of


USER_FIELDS = ("题目原文", "条件清单", "本次查询")
STAGE_LABELS = ("自加限定", "原地打转", "重复核实")


def input_for(row):
    payload = request_body(row["calls"]["Q1"])
    return {key: payload[key] for key in USER_FIELDS}


def fields_and_known(a, b):
    body = input_for(a)
    assert input_for(b) == body
    names = dict.fromkeys(name for row in (a, b)
                          for name in request_body(row["calls"]["Q1"])["已出现过的对象"])
    assert all(isinstance(name, str) for name in names)
    return body, list(names)


def vote_wire(body, prompt, index):
    assert tuple(body) == USER_FIELDS
    return {**FIXED_WIRE, **Q1_CONFIGS[index],
            "messages": [{"role": "system", "content": prompt}, {"role": "user", "content": encode(body)}]}


def run_vote(path, body, prompt, index, client):
    request = vote_wire(body, prompt, index)
    if path.is_file():
        call = read(path)
        assert all(a["receipt"]["request"] == request for a in call["attempts"])
        return call, False
    ids = {condition["id"] for condition in body["条件清单"]}

    def send(folder, key, system, payload, cfg, max_retries=0):
        assert system == prompt and not max_retries
        assert {field: payload[field] for field in USER_FIELDS} == body
        assert cfg["temperature"] == request["temperature"] and cfg["seed"] == request["seed"]
        # Keep the v13.4 validation and retry counts, using the same three fields on each retry.
        receipt = client.complete(request)
        assert receipt["request"] == request
        return receipt["parsed"], receipt["error"], [receipt]

    call = checked(path.parent, f"Q1-vote{index + 1}", prompt, body, {**WIRE, **Q1_CONFIGS[index]},
                   lambda value: validate_q1(value, ids), send)
    save(path, call)
    return call, True


def project(rows, stage_inputs, new_calls, metadata):
    for index, row in enumerate(rows):
        if new_calls is not None:
            body, known = stage_inputs[index]
            votes = new_calls[index]
            targets, vote_state = combine_votes(votes, body["题目原文"], known)
            row["record"].update(targets=targets, verdicts={}, earlier_adopted=[])
            row["calls"]["Q1"] = votes[0]
            row["q1_votes"] = vote_state
            row["selection"]["Q1_discarded_restrictions"] = vote_state["ballots"][0]["rejected"]
            row["truncation_retry"] = any(call["truncation_retry"] for _, call in calls_of(row))
            row["未判"] = [phase for phase, call in calls_of(row) if not call["passed"]]
    result, conds, _ = rebuild(rows, None, metadata)
    if new_calls is not None:
        for row, derived in zip(rows, result["steps"], strict=True):
            row["derived"] = derived
    return result, conds


def q1_shape(rows):
    counts = Counter()
    for row in rows:
        conds = {item["id"] for item in input_for(row)["条件清单"]}
        targets = row["record"]["targets"]
        used = {condition for target in targets for condition in target["conditions"]}
        counts.update(stages=1, conditions=len(used), all_conditions=int(used == conds),
                      asks_a=int("A" in used),
                      named=int(any(target["object"] and target["object"] != ledger.UNKNOWN for target in targets)))
    return counts


def empty_metrics():
    return dict(stages=0, targets_equal=0, restriction_equal=0, tier_equal=0,
                shape={variant: Counter() for variant in VARIANTS}, mechanism_a=Counter(),
                route_a=Counter(), route_both=Counter(), roles=Counter(), gated_route=0, gate_drops=Counter())


def collect(metrics, rows, results, conds, meta):
    for variant in VARIANTS:
        metrics["shape"][variant].update(q1_shape(rows[variant]))
    for left, right, a, b in zip(rows["a"], rows["b"], results["a"]["steps"], results["b"]["steps"], strict=True):
        metrics["stages"] += 1
        metrics["targets_equal"] += left["record"]["targets"] == right["record"]["targets"]
        metrics["restriction_equal"] += left["q1_votes"]["has_restriction"] == right["q1_votes"]["has_restriction"]
        metrics["tier_equal"] += a["tier"] == b["tier"]
        metrics["mechanism_a"].update(label for label in STAGE_LABELS if label in a["labels"])
        metrics["route_a"].update(a["route"])
        metrics["route_both"].update(label for label in ROUTE_LABELS if label in a["route"] and label in b["route"])
    roles, gated, drops = role_summary(results["a"], results["b"], conds, meta)
    metrics["roles"].update(roles)
    metrics["gated_route"] += gated
    metrics["gate_drops"].update(drops)


def load_baseline(source, roster, old_prompt):
    archives, inputs = {}, {}
    for tid, meta in roster["cases"].items():
        assert re.fullmatch(r"[0-9]+__rep1", tid)
        pair = {}
        for variant in VARIANTS:
            raw = (source / tid / f"{variant}.jsonl").read_bytes()
            assert digest(raw) == meta["state_sha256"][variant]
            rows = [json.loads(line) for line in raw.splitlines()]
            assert [row["step"] for row in rows] == list(range(1, len(rows) + 1))
            for row in rows:
                ballots = row["q1_votes"]["ballots"]
                assert [ballot["number"] for ballot in ballots] == [1, 2, 3]
                for index, ballot in enumerate(ballots):
                    original = ballot["call"]["attempts"][0]["receipt"]["request"]
                    assert original["messages"][0]["content"] == old_prompt
                    assert {k: v for k, v in original.items() if k != "messages"} == {**FIXED_WIRE, **Q1_CONFIGS[index]}
            pair[variant] = rows
        archives[tid] = pair
        inputs[tid] = [fields_and_known(a, b) for a, b in zip(pair["a"], pair["b"], strict=True)]
    assert len(archives) == 44 and sum(map(len, inputs.values())) == 519
    return archives, inputs


def main(control, source, work, service, job):
    roster = read(work / "ROSTER.internal.json")
    assert roster["training_only_count"] == 44
    old = (control / "prompt_v134_Q1.txt").read_bytes()
    new = (control / "prompt_v137_Q1.txt").read_bytes()
    assert digest(old) == roster["old_q1_prompt_sha256"] and digest(new) == roster["new_q1_prompt_sha256"]
    prompt = new.decode("utf-8")
    archives, inputs = load_baseline(source, roster, old.decode("utf-8"))
    tasks = [(tid, variant, stage, vote, body)
             for tid, items in inputs.items() for variant in VARIANTS
             for stage, (body, _) in enumerate(items) for vote in range(3)]
    assert len(tasks) == 3114
    clients = end_points(service, job)
    started = monotonic()
    calls, call_counts = {}, {variant: Counter() for variant in VARIANTS}
    sent = 0
    workers = 8
    print(encode({"logical_votes": len(tasks), "workers": workers * len(clients)}), flush=True)
    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=workers)) for _ in clients]
        futures = {}
        for item_index, (tid, variant, stage, vote, body) in enumerate(tasks):
            server = item_index % len(clients)
            path = work / "q1_receipts" / tid / variant / f"{stage + 1:03}" / f"vote-{vote + 1}.json"
            future = pools[server].submit(run_vote, path, body, prompt, vote, clients[server])
            futures[future] = tid, variant, stage, vote
        for future in as_completed(futures):
            key = futures[future]
            call, fresh = future.result()
            calls[key] = call
            attempts = call["attempts"]
            sent += len(attempts) if fresh else 0
            call_counts[key[1]].update(votes=1, requests=len(attempts), reused=int(not fresh),
                truncated=sum(a["receipt"]["finish_reason"] == "length" for a in attempts),
                unjudged=int(not call["passed"]),
                transport_errors=sum(a["receipt"]["http_status"] != 200 for a in attempts))
            if len(calls) == 1 or len(calls) % 50 == 0 or len(calls) == len(tasks):
                progress = dict(done=len(calls), total=len(tasks), counts=call_counts,
                                seconds=round(monotonic() - started, 2))
                save(work / "PROGRESS.json", progress)
                print(encode(progress), flush=True)
    request_seconds = monotonic() - started
    metrics = {phase: empty_metrics() for phase in ("v134", "v137")}
    folder = work / "results_v137"
    for tid, meta in roster["cases"].items():
        for phase in metrics:
            pair, derived = {}, {}
            for variant in VARIANTS:
                source_rows = archives[tid][variant]
                if phase == "v137":
                    rows = deepcopy(source_rows)
                    votes = [[calls[tid, variant, stage, vote] for vote in range(3)] for stage in range(len(rows))]
                else:
                    rows, votes = source_rows, None
                result, conds = project(rows, inputs[tid], votes, meta)
                pair[variant], derived[variant] = rows, result
                if phase == "v137":
                    write(folder / "STATE" / tid / f"{variant}.jsonl", "".join(encode(row) + "\n" for row in rows))
                    write(folder / "CHAIN" / tid / f"{variant}.md", ledger.render(result["record"], result, f"{tid} · {variant}"))
            collect(metrics[phase], pair, derived, conds, meta)
    assert all(value["stages"] == 519 for value in metrics.values())
    assert metrics["v134"]["tier_equal"] == 420 and metrics["v134"]["gated_route"] == 16
    summary = dict(pairs=44, logical_votes=len(tasks), requests_sent=sent, call_counts=call_counts,
                   request_seconds=round(request_seconds, 2), workers=workers * len(clients),
                   metrics=metrics, paired_inputs_exact=True, service_job=job)
    save(work / "SUMMARY.internal.json", summary)
    print(encode(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(value) for value in sys.argv[1:-1]), sys.argv[-1])
