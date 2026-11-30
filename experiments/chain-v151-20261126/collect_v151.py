"""Collect the three writer variants with independent per-pass W3 histories."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from threading import Lock
from time import monotonic

from v14_runner import dump, endpoints, make_wire, read, save, write


ARMS = ("W1", "W2", "W3")
QUESTIONS = "205 18 853 270 301 183 405 202 342 1122".split()
CONTEXT = "前面各步的链"
LEDGER_FIELDS = {"以前各步的查询", "以前各步抽出的事实", "本步返回的文档"}
TURN_TYPES = {"新候选", "确认", "否定", "冲突", "回头", "换方向"}
HANDLING = ("去核实", "先放着", "圆过去", "")
BASES = ("本步返回", "以前步骤的返回", "凭记忆或猜测", "无")


def prior_line(row):
    step = row["step"]
    if not row["passed"]:
        return f"第 {step} 步｜（未判）"
    found = row["parsed"]
    bet = "无" if found["bet"] is None else found["bet"]
    return (f"第 {step} 步｜想做什么：{found['intent']}｜拿到什么：{found['got']}｜"
            f"转折：{found['turn']}｜押：{bet}")


def stage_content(arm, archive, previous):
    raw = archive["user_content"]
    if arm != "W3" or archive["step"] == 1:
        return raw
    body = json.loads(raw)
    assert [r["step"] for r in previous] == list(range(1, archive["step"]))
    assert body[CONTEXT] == "<<PREV_CHAIN>>"
    body[CONTEXT] = [prior_line(row) for row in previous]
    return json.dumps(body, ensure_ascii=False)


def valid_shape(raw):
    if not isinstance(raw, dict) or not all(isinstance(raw.get(k), str) for k in ("intent", "got", "turn", "self_premise")):
        return False
    types, facts, steps = (raw.get(k) for k in ("turn_types", "old_facts_used", "same_target_as"))
    return (
        isinstance(types, list) and len(types) <= 2 and all(isinstance(t, str) and t in TURN_TYPES for t in types)
        and raw.get("conflict_handling") in HANDLING and raw.get("turn_basis") in BASES
        and isinstance(facts, list) and all(type(value) in (str, int) for value in facts)
        and isinstance(steps, list) and all(type(step) is int for step in steps)
        and "bet" in raw and (raw["bet"] is None or isinstance(raw["bet"], str))
    )


def request_wire(prompt, content):
    request = make_wire(prompt, {})
    request["messages"][1]["content"] = content
    return request


def client_call(path, step, content, prompt, client):
    wire = request_wire(prompt, content)
    if path.is_file():
        row = read(path)
        assert row["step"] == step and row["user_content"] == content
        assert all(r["request"] == wire for r in row["receipts"])
        return row
    first = client.complete(wire)
    attempts = [first]
    if first["finish_reason"] == "length":
        attempts.append(client.complete(wire))
    last = attempts[-1]
    passed = last["finish_reason"] != "length" and not last["error"] and valid_shape(last["parsed"])
    row = dict(step=step, user_content=content, parsed=last["parsed"] if passed else None, passed=passed,
               retried=len(attempts) == 2, receipts=attempts)
    save(path, row)
    return row


def load_inputs(path):
    streams = read(path)
    assert set(streams) == set(ARMS) and all(set(rows) == set(QUESTIONS) for rows in streams.values())
    assert all(sum(map(len, by_question.values())) == 106 for by_question in streams.values())
    for qid in QUESTIONS:
        rows = [streams[arm][qid] for arm in ARMS]
        for step, triplet in enumerate(zip(*rows, strict=True), 1):
            assert all(r["step"] == step and isinstance(r["user_content"], str) for r in triplet)
            a, b, c = (json.loads(r["user_content"]) for r in triplet)
            assert set(b) - set(a) == LEDGER_FIELDS and {k: v for k, v in b.items() if k not in LEDGER_FIELDS} == a
            assert c.pop(CONTEXT, None) == ("<<PREV_CHAIN>>" if step > 1 else None) and c == b
    return streams


def tally(count, row):
    count.update(rows=1, calls=len(row["receipts"]), unjudged=int(not row["passed"]),
                 truncated=sum(r["finish_reason"] == "length" for r in row["receipts"]))


def receipt_path(work, arm, qid, variant, step):
    return work / "receipts" / arm / f"{qid}__rep1" / variant / f"{step:03}.json"


def main(control, work, service, job):
    streams = load_inputs(work / "INPUTS_v151.internal.json")
    prompt = (control / "reference/prompt_v151_W.txt").read_bytes().decode("utf-8")
    clients = endpoints(service, job)
    counts = {arm: Counter() for arm in ARMS}
    start = monotonic()
    lock = Lock()

    def run_one(arm, qid, variant, material, server, prior):
        step = material["step"]
        content = stage_content(arm, material, prior)
        row = client_call(receipt_path(work, arm, qid, variant, step), step, content, prompt, clients[server])
        with lock:
            tally(counts[arm], row)
            done = sum(v["rows"] for v in counts.values())
            if done == 1 or done % 20 == 0 or done == 636:
                progress = dict(done=done, total=636, counts=counts, seconds=round(monotonic() - start, 2))
                save(work / "PROGRESS.json", progress)
                print(dump(progress), flush=True)
        return row

    def run_history(qid, variant, server):
        previous = []
        for material in streams["W3"][qid]:
            previous.append(run_one("W3", qid, variant, material, server, previous))

    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        futures = []
        for index, qid in enumerate(QUESTIONS):
            server = index % len(clients)
            for variant in "ab":
                futures.append(pools[server].submit(run_history, qid, variant, server))
        offset = 0
        for arm in ("W1", "W2"):
            for qid in QUESTIONS:
                for material in streams[arm][qid]:
                    server = offset % len(clients)
                    offset += 1
                    for variant in "ab":
                        futures.append(pools[server].submit(run_one, arm, qid, variant, material, server, ()))
        for future in as_completed(futures):
            future.result()
    request_seconds = monotonic() - start
    for arm in ARMS:
        for qid in QUESTIONS:
            for variant in "ab":
                rows = [read(receipt_path(work, arm, qid, variant, material["step"])) for material in streams[arm][qid]]
                write(work / "results_v151" / arm / f"{qid}__rep1" / f"{variant}.jsonl",
                      "".join(dump(row) + "\n" for row in rows))
    assert all(c["rows"] == 212 for c in counts.values())
    summary = dict(trajectories=10, stages=106, counts=counts, request_seconds=round(request_seconds, 2),
                   service_job=job)
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:4]), sys.argv[4])
