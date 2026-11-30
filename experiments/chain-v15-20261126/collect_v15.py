"""Collect W and the two R runs without measuring mechanism quality."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic

from v14_runner import dump, endpoints, make_wire, read, request_body, save, write


IDS = tuple(q + "__rep1" for q in "205 18 853 270 301 183 405 202 342 1122".split())
ARMS = ("W", "R_judge", "R_ideal")
COLUMNS = ("想做什么", "拿到什么", "转折")
W_FIELDS = ("intent", "got", "turn")
TYPES = ("新候选", "确认", "否定", "冲突-去核实", "冲突-先放着", "冲突-圆过去",
         "回头接住旧信息", "换方向", "无")
BASES = ("本步返回", "以前步骤的返回", "凭记忆或猜测", "无")


def writer_body(q1, q3, evidence):
    body = {"题目原文": q1["题目原文"], "条件清单": q1["条件清单"], "查询前的思考": q1["调用前思考"],
            "本次查询": q1["本次查询"], "事实清单": [{"id": fact["key"], **{
                key: fact[key] for key in ("doc", "about", "fact", "conditions", "strength")}} for fact in evidence],
            "读完返回后的思考": q3["下一轮思考"]}
    if "正式答案" in q3:
        body["正式答案"] = q3["正式答案"]
    return body


def chain_line(step, fields):
    parts = [f"{label}：" + " ".join(text.splitlines()) for label, text in zip(COLUMNS, fields, strict=True)]
    return "｜".join((f"第 {step} 步", *parts))


def chain_text(rows):
    return "\n".join(chain_line(row["step"], [row["parsed"][key] for key in W_FIELDS] if row["passed"]
                                else ["（未判）"] * 3) for row in rows)


def ideal_text(steps, count):
    assert set(steps) == {str(i) for i in range(1, count + 1)}
    return "\n".join(chain_line(i, [steps[str(i)][label] for label in COLUMNS]) for i in range(1, count + 1))


def reader_body(first, chain, answer):
    return {"题目原文": first["题目原文"], "条件清单": first["条件清单"],
            "思维链": chain, "交出的答案": answer or "未交卷"}


def valid_shape(kind, value):
    if not isinstance(value, dict):
        return False
    if kind == "W":
        return (all(isinstance(value.get(key), str) for key in (*W_FIELDS, "self_premise"))
                and value.get("turn_type") in TYPES and value.get("turn_basis") in BASES
                and "bet" in value and (value["bet"] is None or isinstance(value["bet"], str)))
    rows = value.get("steps")
    return isinstance(rows, list) and all(
        isinstance(row, dict) and type(row.get("step")) is int and isinstance(row.get("why"), str)
        and isinstance(row.get("mechanisms"), list) and all(isinstance(label, str) for label in row["mechanisms"])
        for row in rows)


def step_checks(value, expected):
    if not isinstance(value, dict) or not isinstance(value.get("steps"), list):
        return None, None
    rows = value["steps"]
    ids = [row.get("step") if isinstance(row, dict) else None for row in rows]
    mismatch = any(type(step) is not int for step in ids) or sorted(ids) != list(range(1, expected + 1))
    return len(rows) != expected, mismatch


def invoke(path, kind, prompt, body, client, step=None):
    wire = make_wire(prompt, body)
    if path.is_file():
        row = read(path)
        assert row.get("step") == step and all(item["request"] == wire for item in row["receipts"])
        return row
    first = client.complete(wire)
    attempts = [first]
    if first["finish_reason"] == "length":
        attempts.append(client.complete(wire))
    last = attempts[-1]
    passed = last["finish_reason"] != "length" and not last["error"] and valid_shape(kind, last["parsed"])
    row = dict(user_content=wire["messages"][1]["content"], parsed=last["parsed"], passed=passed, receipts=attempts)
    if step is not None:
        row = {"step": step, **row}
    save(path, row)
    return row


def sources(manifest, state, ideal):
    assert set(manifest) == set(IDS) and set(ideal) == {tid.split("__")[0] for tid in IDS}
    output = {}
    for tid in IDS:
        data = (state / tid / "a.jsonl").read_bytes()
        assert sha256(data).hexdigest() == manifest[tid]
        rows = [json.loads(line) for line in data.splitlines()]
        assert [r["step"] for r in rows] == list(range(1, len(rows) + 1))
        prepared = []
        for position, row in enumerate(rows, 1):
            before, after = request_body(row, "Q1"), request_body(row, "Q3")
            assert ("正式答案" in after) == (position == len(rows))
            prepared.append(writer_body(before, after, row["record"]["evidence"]))
        output[tid] = {"steps": prepared, "ideal": ideal_text(ideal[tid.split("__")[0]], len(rows))}
    assert sum(len(value["steps"]) for value in output.values()) == 106
    return output


def tally(count, row, expected=None):
    count.update(rows=1, calls=len(row["receipts"]), unjudged=int(not row["passed"]),
                 truncated=sum(r["finish_reason"] == "length" for r in row["receipts"]))
    if expected is not None:
        length_mismatch, step_mismatch = step_checks(row["parsed"], expected)
        count.update(step_count_mismatch=int(length_mismatch is True), step_ids_mismatch=int(step_mismatch is True),
                     step_count_unavailable=int(length_mismatch is None))


def execute(pools, clients, work, groups, prompt, kind, phase, counts, planned):
    launched = monotonic()
    futures = {}
    for index, (arm, tid, step, bodies) in enumerate(groups):
        server = index % len(clients)
        for variant, body in zip("ab", bodies, strict=True):
            path = work / "receipts" / arm / tid / variant / (f"{step:03}.json" if step is not None else "chain.json")
            result = pools[server].submit(invoke, path, kind, prompt, body, clients[server], step)
            futures[result] = arm, tid, variant, step
    rows = {}
    for done, result in enumerate(as_completed(futures), 1):
        arm, tid, variant, step = futures[result]
        rows[arm, tid, variant, step] = row = result.result()
        tally(counts[arm], row, len(planned[tid]["steps"]) if kind == "R" else None)
        if done == 1 or done % 20 == 0 or done == len(futures):
            progress = dict(phase=phase, done=done, total=len(futures), counts=counts,
                            seconds=round(monotonic() - launched, 2))
            save(work / "PROGRESS.json", progress)
            print(dump(progress), flush=True)
    return rows, monotonic() - launched


def main(control, work, state, service, job):
    manifest = read(work / "INPUTS.json")
    assert manifest["training_only_count"] == 10
    planned = sources(manifest["v134_a_state_sha256"], state, read(control / "IDEAL_CHAIN_LINES.internal.json")["chains"])
    clients = endpoints(service, job)
    writer_prompt, reader_prompt = ((control / f"prompt_v15_{name}.txt").read_bytes().decode("utf-8")
                                    for name in ("W", "R"))
    counts = {arm: Counter() for arm in ARMS}
    start = monotonic()
    out = work / "results_v15"
    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        writer_jobs = [("W", tid, step, (body, body)) for tid, item in planned.items()
                       for step, body in enumerate(item["steps"], 1)]
        writers, w_seconds = execute(pools, clients, work, writer_jobs, writer_prompt, "W", "W", counts, planned)
        reader_jobs = []
        for tid, item in planned.items():
            first, answer = item["steps"][0], item["steps"][-1]["正式答案"]
            writer_chains = []
            for variant in "ab":
                rows = [writers["W", tid, variant, num] for num in range(1, len(item["steps"]) + 1)]
                write(out / "W" / tid / f"{variant}.jsonl", "".join(dump(row) + "\n" for row in rows))
                writer_chains.append(reader_body(first, chain_text(rows), answer))
            ideal = reader_body(first, item["ideal"], answer)
            reader_jobs.extend([("R_judge", tid, None, writer_chains), ("R_ideal", tid, None, (ideal, ideal))])
        readers, r_seconds = execute(pools, clients, work, reader_jobs, reader_prompt, "R", "R", counts, planned)
    for (arm, tid, variant, _), row in readers.items():
        save(out / arm / tid / f"{variant}.json", row)
    assert [counts[arm]["rows"] for arm in ARMS] == [212, 20, 20]
    summary = dict(trajectories=10, stages=106, counts=counts, w_seconds=round(w_seconds, 2),
                   r_seconds=round(r_seconds, 2), wall_seconds=round(monotonic() - start, 2), service_job=job)
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:5]), sys.argv[5])
