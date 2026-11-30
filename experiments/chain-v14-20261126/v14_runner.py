"""Run the frozen v14 Judge calls and ledger on the paired training archives."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import sys
from time import monotonic
from urllib.parse import urlsplit

import ledger_v14 as ledger
from judge import HttpJudgeClient, HttpJudgeConfig
from v12_rules import validate_q5


PHASES = ("QP", "QT", "QM", "Q5")
PROMPT_NAMES = {phase: f"prompt_v14_{phase}.txt" for phase in PHASES} | {"Q5": "prompt_v134_Q5.txt"}
MODES = ("paired", "common-a")
FIELDS = ("题目原文", "条件清单", "调用前思考", "本次查询")


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    tmp.replace(path)


def save(path, value):
    write(path, dump(value) + "\n")


def read(path):
    return json.loads(path.read_bytes())


def request_body(row, phase):
    call = row["calls"][phase]
    return json.loads(call["attempts"][0]["receipt"]["request"]["messages"][1]["content"])


def text_of(value):
    if isinstance(value, list):
        return " ".join(text_of(item) for item in value)
    if isinstance(value, dict):
        return value["text"]
    return value or ""


def source_for(row):
    q1, q3 = request_body(row, "Q1"), request_body(row, "Q3")
    after = {key: q3[key] for key in ("下一轮思考", "下一次查询", "正式答案") if key in q3}
    return {"qp": {key: q1[key] for key in FIELDS}, "after": after,
            "before": text_of(q1["调用前思考"]), "question": q1["题目原文"],
            "next_text": " ".join(text_of(value) for value in after.values())}


def phase_bodies(source, evidence):
    qp = source["qp"]
    facts = [{"id": row["key"], "about": row["about"], "fact": row["fact"],
              "conditions": row["conditions"], "strength": row["strength"]} for row in evidence]
    qm = {"条件清单": qp["条件清单"], "本次查询": qp["本次查询"], "事实清单": facts,
          "下一轮思考": source["after"]["下一轮思考"]}
    qt = {"题目原文": qp["题目原文"], **qm}
    if "正式答案" in source["after"]:
        qt["正式答案"] = source["after"]["正式答案"]
    eligible = any(c["effect"] == "支持" for row in evidence for c in row["conditions"])
    return qp, qt, qm if eligible else None


def make_wire(prompt, body, ballot=0):
    return {"model": "gpt-oss-120b", "temperature": 0.7 if ballot else 0, "seed": 2026112004 + ballot,
            "reasoning_effort": "medium", "max_tokens": 16384, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": prompt}, {"role": "user", "content": dump(body)}]}


def validate(phase, value, ids):
    if not isinstance(value, dict):
        return None
    if phase == "QP":
        rows = value.get("premises")
        keys = ("quote", "question_phrase")
        if isinstance(rows, list) and all(isinstance(p, dict) and all(isinstance(p.get(k), str) for k in keys)
                                          for p in rows):
            return {"premises": [{k: p[k] for k in keys} for p in rows]}
    elif phase == "QT":
        rows, believed = value.get("turns"), value.get("believed")
        keys = ("type", "object", "condition", "reason", "fact", "quote", "handling")
        if (isinstance(rows, list) and "believed" in value and (believed is None or isinstance(believed, str))
                and all(isinstance(t, dict) and isinstance(t.get("type"), str) and isinstance(t.get("quote"), str)
                        and all(t.get(k) is None or isinstance(t[k], str) for k in keys) for t in rows)):
            return {"turns": [{k: t.get(k) for k in keys} for t in rows], "believed": believed}
    elif phase == "QM":
        rows = value.get("ignored")
        if isinstance(rows, list) and all(isinstance(k, str) for k in rows):
            return {"ignored": rows}
    elif not validate_q5(value, ids):
        return {key: value[key] for key in ("basis", "basis_conditions", "valid")}
    return None


def invoke(path, phase, request, ids, client):
    if path.is_file():
        call = read(path)
        assert all(r["request"] == request for r in call["attempts"])
        return call
    first = client.complete(request)
    attempts = [first]
    if first["finish_reason"] == "length":
        attempts.append(client.complete(request))
    final = attempts[-1]
    if final["finish_reason"] == "length":
        error, parsed = "output_truncated", None
    elif final["error"]:
        error, parsed = final["error"], None
    else:
        parsed = validate(phase, final["parsed"], ids)
        error = "invalid_schema" if parsed is None else None
    assert all(r["request"] == request for r in attempts)
    call = {"attempts": attempts, "parsed": parsed, "error": error}
    save(path, call)
    return call


def check_answers(record, source, conds, votes, qt, qm):
    def check(value):
        return ledger.check_step({**record, "v14": value}, conds, source["before"],
                                 source["next_text"], source["question"])

    drops = Counter()
    ballots = []
    for vote in votes:
        checked = check(vote["parsed"] or {})
        ballots.append(checked["premises"])
        drops.update(reason for _, reason in checked["dropped"])
    nonempty = [items for items in ballots if items]
    draft = (qt["parsed"] or {}) | ((qm["parsed"] or {}) if qm else {})
    checked = check(draft)
    drops.update(reason for _, reason in checked["dropped"])
    known = {row["key"] for row in record["evidence"]}
    drops["unknown turn fact reference cleared"] += sum(
        bool(check({"turns": [turn]})["turns"]) for turn in draft.get("turns", [])
        if turn.get("fact") and turn["fact"] not in known)
    proposed = draft.get("believed")
    if proposed and proposed.strip().lower() not in ("null", "none") and not checked["believed"]:
        drops["object not named in the thinking"] += 1
    drops["ineligible fact"] += len(draft.get("ignored", [])) - len(checked["ignored"])
    return {key: checked[key] for key in ("turns", "believed", "ignored")} | {
        "premises": nonempty[0] if len(nonempty) >= 2 else [], "premise_ballots": ballots,
        "drop_counts": dict(+drops)}


def q5_body(common, history, turn):
    object_name = turn["object"]
    evidence = [{"id": ev["key"], "text": ev["text"], "about": ev["about"]} for ev in history
                if ledger.same(object_name, ev["about"])]
    return common | {"对象": object_name, "理由": turn.get("reason") or "", "证据原句": evidence}


def collect_pair(left, right):
    a, both, gated = Counter(), Counter(), Counter()
    exact, exact_after_negative_gate = 0, 0
    for x, y in zip(left, right, strict=True):
        x, y = x["labels"], y["labels"]
        a.update(x)
        both.update(set(x) & set(y))
        gated.update(ledger.gate(x, y))
        exact += set(x) == set(y)
        exact_after_negative_gate += set(x).intersection(ledger.POS) == set(y).intersection(ledger.POS)
    return dict(a=a, both=both, gated=gated, exact=exact, exact_after_negative_gate=exact_after_negative_gate)


def open_archives(manifest, v134, v137, mode):
    cases = {}
    for tid, meta in manifest.items():
        pair = {}
        for version, root in (("v134", v134), ("v137", v137)):
            pair[version] = {}
            for variant in "ab":
                raw = (root / tid / f"{variant}.jsonl").read_bytes()
                assert sha256(raw).hexdigest() == meta[version][variant]
                pair[version][variant] = [json.loads(line) for line in raw.splitlines()]
        items = []
        for stage, (a, b, qa, qb) in enumerate(zip(pair["v134"]["a"], pair["v134"]["b"],
                                                    pair["v137"]["a"], pair["v137"]["b"], strict=True), 1):
            assert all(row["step"] == row["record"]["step"] == stage for row in (a, b, qa, qb))
            source = source_for(a)
            assert source == source_for(b)
            rows = {}
            for variant, old, q1 in (("a", a, qa), ("b", b, qb)):
                record = old["record"] | {"targets": q1["record"]["targets"]}
                evidence = (old if mode == "paired" else a)["record"]["evidence"]
                rows[variant] = (old, record | {"evidence": evidence}, source)
            items.append(rows)
        cases[tid] = items
    assert len(cases) == 44 and sum(map(len, cases.values())) == 519
    return cases


def run_stage(folder, item, history, prompts, client):
    old, record, source = item
    qp, qt, qm = phase_bodies(source, record["evidence"])
    common = {key: qp[key] for key in ("题目原文", "条件清单")}
    conds = [row["id"] for row in qp["条件清单"]]

    def call(phase, body, suffix="", ballot=0):
        return invoke(folder / f"{phase}{suffix}.json", phase, make_wire(prompts[phase], body, ballot),
                      set(conds), client)

    votes = [call("QP", qp, f"-{ballot + 1}", ballot) for ballot in range(3)]
    qt_result = call("QT", qt)
    qm_result = call("QM", qm) if qm is not None else None
    check = check_answers(record, source, conds, votes, qt_result, qm_result)
    q5, verdicts = [], {}
    for turn in check["turns"]:
        if turn["type"] == "否定":
            response = call("Q5", q5_body(common, history, turn), f"-{len(q5) + 1}")
            q5.append(response)
            if response["parsed"] is not None:
                verdicts.setdefault(turn["object"], response["parsed"])
    return old | {"record": record | {"v14": check | {"verdicts": verdicts, "receipts": {
        "QP": votes, "QT": [qt_result], "QM": [qm_result] if qm_result else [], "Q5": q5}}}}


def counts(rows):
    calls = {phase: Counter() for phase in PHASES}
    drops, shape = Counter(), Counter()
    for row in rows:
        step = row["record"]["v14"]
        for phase, receipts in step["receipts"].items():
            for call in receipts:
                attempts = call["attempts"]
                calls[phase].update(logical=1, requests=len(attempts), unjudged=int(call["parsed"] is None),
                    truncated=sum(r["finish_reason"] == "length" for r in attempts),
                    http_errors=sum(r["http_status"] != 200 for r in attempts))
        drops.update(step["drop_counts"])
        shape.update(stages=1, steps_with_premises=int(bool(step["premises"])),
                     steps_with_believed=int(bool(step["believed"])), ignored=len(step["ignored"]))
        shape.update(turn["type"] for turn in step["turns"])
    return {"calls": calls, "drops": drops, "shape": shape}


def project(rows, items):
    sources = {i[1]["step"]: i[2] for i in items}
    first = sources[1]
    record = {"conditions": [item["id"] for item in first["qp"]["条件清单"]],
              "steps": [r["record"] for r in rows]}
    derived = ledger.run(record, {i: src["before"] for i, src in sources.items()},
                         {i: src["next_text"] for i, src in sources.items()}, first["question"])
    return [row | {"derived_v14": result} for row, result in zip(rows, derived["steps"], strict=True)]


def endpoints(service, job):
    receipt = read(service)
    assert receipt["passed"] == receipt["expected"] == 4
    svc = receipt["service"]
    assert str(svc["job"]) == job and svc["tp"] == 1 and svc["replicas"] == 4
    assert len(set(svc["endpoints"])) == 4
    clients = []
    for endpoint in svc["endpoints"]:
        url = urlsplit(endpoint)
        assert url.scheme == "http" and url.hostname == "127.0.0.1" and url.path == "/v1"
        assert url.port and not (url.username or url.password or url.query or url.fragment)
        with_response = HTTPConnection(url.hostname, url.port, timeout=10)
        try:
            with_response.request("GET", "/v1/models")
            reply = with_response.getresponse()
            assert reply.status == 200 and "gpt-oss-120b" in {x["id"] for x in json.loads(reply.read())["data"]}
        finally:
            with_response.close()
        clients.append(HttpJudgeClient(HttpJudgeConfig(endpoint, "gpt-oss-120b", enabled=True)))
    return clients


def summarize(rows):
    by_pass = {variant: [r for pair in rows.values() for r in pair[variant]] for variant in "ab"}
    comparison = collect_pair(*( [r["derived_v14"] for r in by_pass[variant]] for variant in "ab"))
    extra = Counter()
    for a, b in zip(by_pass["a"], by_pass["b"], strict=True):
        ra, rb = (row["record"]["v14"]["receipts"] for row in (a, b))
        for phase in PHASES:
            wire_a, wire_b = ([call["attempts"][0]["request"] for call in receipts[phase]]
                              for receipts in (ra, rb))
            extra[phase] += wire_a != wire_b
        extra["QM trigger differs"] += bool(ra["QM"]) != bool(rb["QM"])
    return {"per_pass": {variant: counts(data) for variant, data in by_pass.items()},
            "mechanisms": comparison, "different_inputs": extra}


def main(control, work, v134, v137, service, job, mode):
    assert mode in MODES
    manifest = read(work / "SOURCES.internal.json")
    assert manifest["train_only"] == 44
    cases = open_archives(manifest["files"], v134, v137, mode)
    clients = endpoints(service, job)
    prompts = {phase: (control / name).read_bytes().decode("utf-8") for phase, name in PROMPT_NAMES.items()}
    started = monotonic()
    completed = 0
    stats = Counter()
    rows = {tid: {variant: [None] * len(items) for variant in "ab"} for tid, items in cases.items()}
    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        futures = {}
        for tid, items in cases.items():
            for variant in "ab":
                history = []
                for index, pair in enumerate(items):
                    item = pair[variant]
                    history = history + item[1]["evidence"]
                    number = len(futures) % len(clients)
                    folder = work / "receipts" / tid / variant / f"{index + 1:03}"
                    future = pools[number].submit(run_stage, folder, item, history, prompts, clients[number])
                    futures[future] = tid, variant, index
        for future in as_completed(futures):
            tid, variant, index = futures[future]
            result = future.result()
            rows[tid][variant][index] = result
            completed += 1
            for phase, values in counts([result])["calls"].items():
                stats[phase] += values["requests"]
                stats["truncated"] += values["truncated"]
                stats["unjudged"] += values["unjudged"]
            if completed % 25 == 0 or completed in (1, len(futures)):
                progress = dict(done=completed, total=len(futures), calls=stats, seconds=round(monotonic() - started, 2))
                save(work / "PROGRESS.json", progress)
                print(dump(progress), flush=True)
    request_seconds = monotonic() - started
    for tid, pair in rows.items():
        for variant, data in pair.items():
            pair[variant] = project(data, [item[variant] for item in cases[tid]])
            path = work / "results_v14" / "STATE" / tid / f"{variant}.jsonl"
            write(path, "".join(dump(row) + "\n" for row in pair[variant]))
    summary = summarize(rows) | {"pairs": 44, "stages": 519, "evidence_mode": mode,
                                  "request_seconds": round(request_seconds, 2), "service_job": job}
    assert summary["different_inputs"]["QP"] == 0
    if mode == "common-a":
        assert summary["different_inputs"]["QT"] == summary["different_inputs"]["QM"] == 0
    save(work / "SUMMARY.internal.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:6]), *sys.argv[6:])
