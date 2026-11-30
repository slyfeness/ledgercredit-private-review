"""Replay one edited system prompt on the frozen a/b Q2 request streams."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import re
import sys
from time import monotonic
from urllib.parse import urlsplit

import credit_v22 as credit
import ledger_v135 as ledger
from judge import HttpJudgeClient, HttpJudgeConfig
from v113_runner import materialize
from v134_pair import calls_of
from v134_rules import check_document_facts, facts_with_broad


VARIANTS = ("a", "b")
ROUTE_LABELS = ("知错不改", "坚持无据候选", "沿限定走")
USER_FIELDS = {"题目原文", "条件清单", "本步目标", "返回句子", "已提到的候选"}
FIXED_WIRE = {"model": "gpt-oss-120b", "temperature": 0, "seed": 2026112004,
              "reasoning_effort": "medium", "max_tokens": 16384, "response_format": {"type": "json_object"}}


def read(path):
    return json.loads(path.read_bytes())


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def save(path, value):
    write(path, encode(value) + "\n")


def digest(data):
    return sha256(data).hexdigest()


def wire(original, prompt):
    request = deepcopy(original["attempts"][0]["receipt"]["request"])
    assert {k: v for k, v in request.items() if k != "messages"} == FIXED_WIRE
    system, user = request["messages"]
    assert (system["role"], user["role"]) == ("system", "user")
    payload = json.loads(user["content"])
    assert payload.keys() == USER_FIELDS and len(payload["返回句子"]) == 1
    assert str(payload["返回句子"][0]["docid"]) == original["docid"]
    system["content"] = prompt
    return request, payload


def classify(receipt):
    if receipt["finish_reason"] == "length":
        return ["output_truncated"]
    if receipt["error"]:
        return [receipt["error"]]
    return check_document_facts(receipt["parsed"])


def run_call(path, original, prompt, client):
    request, _ = wire(original, prompt)
    if path.is_file():
        call = read(path)
        assert call["docid"] == original["docid"]
        assert all(a["receipt"]["request"] == request for a in call["attempts"])
        return call, False
    first = client.complete(request)
    errors = classify(first)
    attempts = [{"attempt": 1, "receipt": first, "truncation_retry": False, "errors": errors}]
    if first["finish_reason"] == "length":
        second = client.complete(request)
        errors = classify(second)
        attempts.append({"attempt": 1, "receipt": second, "truncation_retry": True, "errors": errors})
    final = attempts[-1]["receipt"]
    assert all(a["receipt"]["request"] == request for a in attempts)
    call = {"docid": original["docid"], "passed": not errors, "parsed": final["parsed"] if not errors else None,
            "attempts": attempts, "truncation_retry": len(attempts) == 2,
            "truncation_retry_count": len(attempts) - 1,
            "truncation_retry_truncated": int(len(attempts) == 2 and final["finish_reason"] == "length")}
    save(path, call)
    return call, True


def request_body(call):
    if isinstance(call, list):
        call = call[0]
    return json.loads(call["attempts"][0]["receipt"]["request"]["messages"][1]["content"])


def later_text(source):
    thinking = " ".join(x.get("text", "") if isinstance(x, dict) else str(x)
                        for x in (source.get("下一轮思考") or []))
    return thinking + " " + " ".join(map(str, source.get("下一次查询") or [])) + " " + str(source.get("正式答案") or "")


def extract(call):
    payload = request_body(call)
    doc, = payload["返回句子"]
    shown = {sentence["id"] for sentence in doc["sentences"]}
    ids = {condition["id"] for condition in payload["条件清单"]}
    facts, rejected = facts_with_broad(call["parsed"] or {"facts": []}, ids, shown)
    citations = {sentence["id"]: {"docid": str(doc["docid"]), "text": sentence["text"]}
                 for sentence in doc["sentences"]}
    names = [target.get("object") for target in payload["本步目标"]]
    names.extend(payload["已提到的候选"])
    assert all(name is None or isinstance(name, str) for name in names)
    disagreements = [fact for fact in facts if any(condition["effect"] == "冲突" for condition in fact["conditions"])]
    stats = Counter(facts=len(facts), negative=len(disagreements), negative_other=sum(
        not any(ledger.same(fact["about"], name) for name in names if name) for fact in disagreements))
    return facts, [{"docid": call["docid"], **item} for item in rejected], citations, stats


def rebuild(rows, new_calls, metadata):
    first = request_body(rows[0]["calls"]["Q1"])
    conds = [item["id"] for item in first["条件清单"]]
    returns, next_text = {}, {}
    summaries = Counter()
    for row_idx, row in enumerate(rows):
        step = row["step"]
        calls = new_calls[row_idx] if new_calls is not None else row["calls"]["Q2"]
        facts, rejected, citations = [], [], {}
        for call in calls:
            phase_facts, phase_rejected, phase_citations, counts = extract(call)
            facts.extend(phase_facts)
            rejected.extend(phase_rejected)
            citations.update(phase_citations)
            summaries.update(counts)
        returns[step] = " ".join(sentence["text"] for call in calls
                                 for doc in request_body(call)["返回句子"] for sentence in doc["sentences"])
        next_text[step] = later_text(request_body(row["calls"]["Q3"]))
        if new_calls is not None:
            evidence = materialize({"facts": facts}, citations, step)
            for ev, source in zip(evidence, facts, strict=True):
                ev["broad"] = source["broad"]
                if metadata["gold"] and ev["text"] and not ledger.norm(ev["text"]):
                    ev["text"] = ""
            row["record"].update(evidence=evidence, verdicts={}, earlier_adopted=[])
            row["calls"]["Q2"] = calls
            row["selection"]["Q2_discarded_facts"] = rejected
            row["unjudged_q2_documents"] = [call["docid"] for call in calls if not call["passed"]]
            row["truncation_retry"] = any(call["truncation_retry"] for _, call in calls_of(row))
            row["未判"] = [phase for phase, call in calls_of(row) if not call["passed"]]
    record = {"query_id": metadata["qid"], "group": metadata["group"], "conditions": conds,
              "steps": [row["record"] for row in rows]}
    result = ledger.run(record, returns, metadata["gold"], metadata["t_belief"], first["题目原文"], next_text)
    if new_calls is not None:
        for row, derived in zip(rows, result["steps"], strict=True):
            row["derived"] = derived
    summaries["stages"] = len(rows)
    return result, conds, summaries


def role_summary(primary, secondary, conds, metadata):
    y = metadata["group"] == "C"
    outcome = {"Y": y, "submitted": metadata["group"] in ("C", "W")}
    has_final = outcome["submitted"] or metadata["tokens"].get("F", 0) > 0
    params = dict(credit.PARAMS)
    def score_pass(result):
        return credit.extract_events(result["record"]["steps"], result["steps"], conds,
                                     outcome, has_final, None, metadata["gold"], params)
    units, positives, raw, _ = score_pass(primary)
    _, _, raw_b, _ = score_pass(secondary)
    gated = credit.gate_two_pass(raw, raw_b)
    roles, weights = credit.assign_roles(units, positives, gated, y, None, params)
    counts = {int(unit) if unit.isdigit() else unit: count for unit, count in metadata["tokens"].items()}
    nu = credit.token_shares(units, counts)
    advantages, _ = credit.allocate(units, nu, 1.0 if y else -1.0, roles, weights, params)
    assert all(isinstance(value, float | int) for value in advantages.values())
    before = Counter(credit.event_family(tag) for items in raw.values() for _, tag in items)
    after = Counter(credit.event_family(tag) for items in gated.values() for _, tag in items)
    return Counter(roles.values()), after["route"], before - after


def end_points(service, expected_job):
    receipt = read(service)
    assert receipt["passed"] == receipt["expected"] == 4
    svc = receipt["service"]
    assert svc["job"] == expected_job and svc["tp"] == 1 and svc["replicas"] == 4
    assert len(svc["endpoints"]) == len(set(svc["endpoints"])) == 4
    clients = []
    for endpoint in svc["endpoints"]:
        parsed = urlsplit(endpoint)
        assert parsed.scheme == "http" and parsed.hostname == "127.0.0.1" and parsed.path == "/v1"
        assert parsed.port and not (parsed.username or parsed.password or parsed.query or parsed.fragment)
        health = HTTPConnection(parsed.hostname, parsed.port, timeout=10)
        try:
            health.request("GET", "/v1/models")
            response = health.getresponse()
            assert response.status == 200
            assert "gpt-oss-120b" in {item["id"] for item in json.loads(response.read())["data"]}
        finally:
            health.close()
        clients.append(HttpJudgeClient(HttpJudgeConfig(endpoint, "gpt-oss-120b", enabled=True)))
    return clients


def main(control, source, work, service, expected_job):
    prompt = (control / "prompt_v136_Q2.txt").read_bytes().decode("utf-8")
    roster = read(work / "ROSTER.internal.json")
    assert len(roster["cases"]) == roster["training_only_count"] == 44
    old_prompt = (control / "prompt_v134_Q2.txt").read_bytes().decode("utf-8")
    assert digest(prompt.encode("utf-8")) == roster["new_prompt_sha256"]
    assert digest(old_prompt.encode("utf-8")) == roster["old_prompt_sha256"]
    tasks, archives = [], {}
    for tid, meta in roster["cases"].items():
        assert re.fullmatch(r"[0-9]+__rep1", tid)
        for variant in VARIANTS:
            raw = (source / tid / f"{variant}.jsonl").read_bytes()
            assert digest(raw) == meta["state_sha256"][variant]
            rows = [json.loads(line) for line in raw.splitlines()]
            assert [row["step"] for row in rows] == list(range(1, len(rows) + 1))
            archives[tid, variant] = rows
            for i, row in enumerate(rows):
                for j, call in enumerate(row["calls"]["Q2"]):
                    first = call["attempts"][0]["receipt"]["request"]
                    assert first["messages"][0]["content"] == old_prompt
                    wire(call, prompt)
                    path = work / "q2_receipts" / tid / variant / f"{i + 1:03}" / f"{j + 1:02}.json"
                    tasks.append((tid, variant, i, j, path, call))
    counts = Counter(variant for _, variant, *_ in tasks)
    assert dict(counts) == roster["logical_q2"] and len(archives) == 88
    clients = end_points(service, expected_job)
    started = monotonic()
    calls, newly_sent = {}, 0
    call_counts = {variant: Counter() for variant in VARIANTS}
    workers_per_replica = 8
    print(encode({"logical_q2": counts, "workers": workers_per_replica * len(clients)}), flush=True)
    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=workers_per_replica)) for _ in clients]
        futures = {}
        for index, (tid, variant, step, j, path, original) in enumerate(tasks):
            server = index % len(clients)
            future = pools[server].submit(run_call, path, original, prompt, clients[server])
            futures[future] = (tid, variant, step, j)
        for future in as_completed(futures):
            key = futures[future]
            result, fresh = future.result()
            calls[key] = result
            attempts = result["attempts"]
            newly_sent += len(attempts) if fresh else 0
            counts = call_counts[key[1]]
            counts.update(logical=1, requests=len(attempts), reused=int(not fresh),
                          truncated=sum(item["receipt"]["finish_reason"] == "length" for item in attempts),
                          unjudged=int(not result["passed"]), transport_errors=sum(
                              item["receipt"]["http_status"] != 200 for item in attempts))
            if len(calls) == 1 or len(calls) % 50 == 0 or len(calls) == len(tasks):
                progress = {"done": len(calls), "total": len(tasks), "counts": call_counts,
                            "seconds": round(monotonic() - started, 2)}
                save(work / "PROGRESS.json", progress)
                print(encode(progress), flush=True)
    request_seconds = monotonic() - started
    stages, tier_agreement, route_a, route_both, details = {}, {}, {}, {}, {}
    fact_counts, role_counts, gate_drops, retained = {}, {}, {}, {}
    for phase in ("v134", "v136"):
        stages[phase] = tier_agreement[phase] = retained[phase] = 0
        route_a[phase], route_both[phase], role_counts[phase], gate_drops[phase] = (Counter() for _ in range(4))
        details[phase] = []
        fact_counts[phase] = {variant: Counter() for variant in VARIANTS}
    for tid, meta in roster["cases"].items():
        built = {"v134": {}, "v136": {}}
        for variant in VARIANTS:
            rows = archives[tid, variant]
            new_calls = [[calls[tid, variant, i, j] for j, _ in enumerate(row["calls"]["Q2"])]
                         for i, row in enumerate(rows)]
            for phase in ("v134", "v136"):
                updated = deepcopy(rows) if phase == "v136" else rows
                result, conds, facts = rebuild(updated, new_calls if phase == "v136" else None, meta)
                fact_counts[phase][variant].update(facts)
                built[phase][variant] = result
                if phase == "v136":
                    folder = work / "results_v136"
                    write(folder / "STATE" / tid / (variant + ".jsonl"), "".join(encode(row) + "\n" for row in updated))
                    write(folder / "CHAIN" / tid / (variant + ".md"),
                          ledger.render(result["record"], result, f"{tid} · {variant}"))
        for phase, pair in built.items():
            for left, right in zip(pair["a"]["steps"], pair["b"]["steps"], strict=True):
                stages[phase] += 1
                tier_agreement[phase] += left["tier"] == right["tier"]
                for label in ROUTE_LABELS:
                    route_a[phase][label] += label in left["route"]
                    if label in left["route"] and label in right["route"]:
                        route_both[phase][label] += 1
                        if label == "知错不改":
                            details[phase].append({"trajectory_id": tid, "step": left["step"]})
            roles, count, drops = role_summary(pair["a"], pair["b"], conds, meta)
            role_counts[phase].update(roles)
            retained[phase] += count
            gate_drops[phase].update(drops)
    assert stages == {"v134": 519, "v136": 519}
    assert tier_agreement["v134"] == 420 and retained["v134"] == 16
    assert route_both["v134"] == {"坚持无据候选": 8, "沿限定走": 8}
    summary = {"logical_q2": len(tasks), "call_counts": call_counts, "new_requests": newly_sent,
               "request_seconds": round(request_seconds, 2), "workers": workers_per_replica * len(clients),
               "fact_counts": fact_counts, "stages": stages, "tier_agreement": tier_agreement,
               "route_a": route_a, "route_both": route_both, "knowing_error_both": details,
               "role_counts": role_counts, "gated_route_events": retained, "gate_drops": gate_drops,
               "same_user_message": True, "service_job": expected_job, "pairs": 44}
    save(work / "SUMMARY.internal.json", summary)
    print(encode(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(value) for value in sys.argv[1:-1]), sys.argv[-1])
