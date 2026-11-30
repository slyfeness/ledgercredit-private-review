"""Connect the frozen v16 ledger to the resident Judge and record each call."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from threading import Lock
from time import monotonic

from collect_v151 import QUESTIONS, client_call as writer_call
import ledger_v16 as ledger
from v14_runner import dump, endpoints, make_wire, read, save, write


GOLD_FIELD = "正确答案（只给阅卷人看）"
TYPES = {"T": ("T",), "D": ("D",), "DG": ("DG",), "V16": ("C", "V"),
         "V16G": ("C", "V"), "V16GQ": ("Q", "V")}


def objects(value, validate_item):
    return isinstance(value, list) and all(isinstance(x, dict) and validate_item(x) for x in value)


def strings(value):
    return isinstance(value, list) and all(isinstance(i, str) for i in value)


def valid_text(value, *fields):
    return all(isinstance(value.get(field), str) for field in fields)


def validate(kind, row):
    if not isinstance(row, dict):
        return False
    if kind == "T":
        same = row.get("same_target_as")
        return (objects(row.get("targets"), lambda x: valid_text(x, "object") and strings(x.get("conditions")))
                and objects(row.get("premises"), lambda x: valid_text(x, "quote", "what"))
                and isinstance(same, list) and all(type(x) in (str, int) for x in same)
                and strings(row.get("still_used")))
    if kind in ("D", "DG"):
        def valid_fact(fact):
            needed = ("object", "quote", "answer_relation") if kind == "DG" else ("object", "quote")
            return (valid_text(fact, *needed)
                    and objects(fact.get("conditions"), lambda x: valid_text(x, "id", "effect")))

        return objects(row.get("facts"), valid_fact)
    if kind == "C":
        def valid_change(change):
            return (valid_text(change, "type", "object", "said_in", "quote", "basis")
                    and all(change.get(k) is None or isinstance(change[k], str)
                            for k in ("condition", "reason", "handling"))
                    and strings(change.get("facts")))

        return ("bet" in row and (row["bet"] is None or isinstance(row["bet"], str))
                and objects(row.get("changes"), valid_change))
    if kind == "Q":
        def optional_text(item, fields):
            return all(item.get(key) is None or isinstance(item[key], str) for key in fields)

        def claim(item):
            return valid_text(item, "object", "condition", "said_in", "quote")

        return ("bet" in row and (row["bet"] is None or isinstance(row["bet"], str))
                and objects(row.get("answers"), lambda x: valid_text(x, "qid") and type(x.get("said")) is bool
                            and optional_text(x, ("said_in", "quote", "reason", "handling")))
                and objects(row.get("memory_claims"), claim) and objects(row.get("self_conflicts"),
                            lambda x: claim(x) and optional_text(x, ("handling",))))
    return (kind == "V" and type(row.get("in_question")) is bool and strings(row.get("contradicted_by"))
            and valid_text(row, "verdict", "why"))


def input_keys(value):
    if isinstance(value, dict):
        yield from value
        for child in value.values():
            yield from input_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from input_keys(child)


def guard(arm, kind, body, gold):
    assert kind in TYPES[arm]
    if kind == "DG":
        assert isinstance(gold, str) and gold and body[GOLD_FIELD] == gold
    else:
        assert not {GOLD_FIELD, "answer_relation"}.intersection(input_keys(body))


def request_wire(prompt, body):
    request = make_wire(prompt, {})
    request["messages"][1]["content"] = json.dumps(body, ensure_ascii=False)
    return request


def response_status(kind, last):
    if last["finish_reason"] == "length":
        return "output_truncated"
    if last["error"]:
        return last["error"]
    return None if validate(kind, last["parsed"]) else "invalid_schema"


class Recorder:
    def __init__(self, folder, arm, gold, client, report):
        self.folder, self.arm, self.gold, self.client, self.report = folder, arm, gold, client, report
        self.rows = []

    def __call__(self, kind, prompt, body):
        guard(self.arm, kind, body, self.gold)
        wire = request_wire(prompt, body)
        path = self.folder / f"{len(self.rows) + 1:04}.json"
        if path.is_file():
            row = read(path)
            assert row["kind"] == kind and all(attempt["request"] == wire for attempt in row["receipts"])
        else:
            first = self.client.complete(wire)
            receipts = [first]
            if first["finish_reason"] == "length":
                receipts.append(self.client.complete(wire))
            last = receipts[-1]
            error = response_status(kind, last)
            row = dict(kind=kind, user_content=wire["messages"][1]["content"], raw_output=last["raw_response"],
                       parsed=last["parsed"] if not error else None, parsed_success=last["error"] is None
                       and isinstance(last["parsed"], dict), passed=error is None, error=error,
                       retried=len(receipts) == 2, receipts=receipts)
            save(path, row)
        self.rows.append(row)
        self.report(self.arm, kind, row)
        return row["parsed"]


def materials(input_path, gold_path, previous_path, w2_prompt_path, baseline):
    inputs, gold, w2 = read(input_path), read(gold_path), read(previous_path)["W2"]
    assert set(inputs) == set(gold) == set(w2) == set(QUESTIONS)
    assert all(isinstance(x, str) and x for x in gold.values())
    assert sha256(previous_path.read_bytes()).hexdigest() == baseline["v151_inputs_sha256"]
    assert sha256(w2_prompt_path.read_bytes()).hexdigest() == baseline["v151_prompt_sha256"]
    counts = Counter()
    for qid in QUESTIONS:
        steps = inputs[qid]["steps"]
        assert [st["step"] for st in steps] == [item["step"] for item in w2[qid]] == list(range(1, len(steps) + 1))
        assert all("text" in d and "title" in d for st in steps for d in st["docs"] if d["status"] == "新")
        assert json.loads(w2[qid][0]["user_content"])["题目原文"] == inputs[qid]["question"]
        counts["stages"] += len(steps)
        counts["new_docs"] += sum(d["status"] == "新" for st in steps for d in st["docs"])
    assert counts["stages"] == 106
    return inputs, gold, w2, w2_prompt_path.read_bytes().decode("utf-8"), counts


def tally(count, row):
    count.update(logical=1, calls=len(row["receipts"]), unjudged=int(not row["passed"]),
                 truncated=sum(r["finish_reason"] == "length" for r in row["receipts"]))


def dump_lines(path, rows):
    write(path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


class CachedOnly:
    def complete(self, request):
        raise AssertionError("The eligible T/W2 receipt is missing")


def main(control, work, service, previous, w2_prompt_path, old_work, job):
    baseline = read(work / "PREFLIGHT.json")
    assert baseline["training_only"] == 10
    inputs, gold, writers, w2_prompt, sizes = materials(
        work / "INPUTS_v16.internal.json", work / "GOLD_v16.internal.json", previous, w2_prompt_path, baseline)
    prompts = ledger.load_prompts(str(control / "reference"))
    out = work / "results_v16"
    stats = {arm: {kind: Counter() for kind in kinds} for arm, kinds in (TYPES | {"W2": ("W2",)}).items()}
    required = 2 * (sizes["stages"] * 5 + sizes["new_docs"] * 2)
    lock = Lock()
    start = monotonic()
    completed = reused = 0

    def progress():
        progress = dict(done=completed, baseline_without_v=required, reused_attempts=reused, counts=stats,
                        seconds=round(monotonic() - start, 2))
        save(work / "PROGRESS.json", progress)
        print(dump(progress), flush=True)

    def record(arm, kind, row):
        nonlocal completed, reused
        with lock:
            tally(stats[arm][kind], row)
            completed += 1
            if arm in ("T", "W2"):
                reused += len(row["receipts"])
            if completed % 25 == 0:
                progress()

    clients = endpoints(service, job)
    ordered = sorted(QUESTIONS, key=lambda q: len(inputs[q]["steps"]), reverse=True)
    targets, policies, plans = {}, {}, {}
    cached = CachedOnly()
    for qid in ordered:
        tid = f"{qid}__rep1"
        for variant in "ab":
            pair = qid, variant
            caller = Recorder(old_work / "receipts" / "T" / tid / variant, "T", None, cached, record)
            targets[pair] = ledger.run_targets(inputs[qid], caller, prompts)
            save(out / "T" / tid / f"{variant}.json", targets[pair])
            dump_lines(out / "T" / tid / f"{variant}.calls.jsonl", caller.rows)
            rows = []
            for item in writers[qid]:
                step = item["step"]
                path = old_work / "receipts" / "W2" / tid / variant / f"{step:03}.json"
                row = writer_call(path, step, item["user_content"], w2_prompt, cached)
                record("W2", "W2", row)
                rows.append(row)
            dump_lines(out / "W2" / tid / f"{variant}.jsonl", rows)
            for arm in ("D", "DG"):
                key = arm, qid, variant
                packets = []
                plans[key] = packets
                answer = gold[qid] if arm == "DG" else None
                ledger.run_docs(inputs[qid], targets[pair], lambda *args: packets.append(args), prompts,
                                use_gold=arm == "DG", gold=answer)
    assert reused == 424 and sum(map(len, plans.values())) == 1080
    progress()

    def ask_doc(key, index, packet, server):
        arm, qid, variant = key
        folder = work / "receipts" / arm / f"{qid}__rep1" / variant / f"{index:04}"
        caller = Recorder(folder, arm, gold[qid] if arm == "DG" else None, clients[server], record)
        caller(*packet)
        return caller.rows[0]

    def run_chain(arm, qid, variant, server, documents, mode):
        tid = f"{qid}__rep1"
        caller = Recorder(work / "receipts" / arm / tid / variant, arm, None, clients[server], record)
        rows = ledger.run_chain(inputs[qid], targets[qid, variant], documents, caller, prompts,
                                mode=mode, gold=gold[qid])
        dump_lines(out / arm / tid / f"{variant}.jsonl", rows)
        dump_lines(out / arm / tid / f"{variant}.calls.jsonl", caller.rows)

    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        submitted = {}
        for key, packets in plans.items():
            submitted[key] = []
            for index, packet in enumerate(packets, 1):
                server = sum(len(v) for v in submitted.values()) % len(clients)
                submitted[key].append(pools[server].submit(ask_doc, key, index, packet, server))
        for key, futures in submitted.items():
            arm, qid, variant = key
            replies = [future.result() for future in futures]
            consumed = iter(zip(plans[key], replies, strict=True))

            def recall(kind, prompt, body):
                packet, response = next(consumed)
                assert packet == (kind, prompt, body)
                return response["parsed"]

            docs, ledger_calls = ledger.run_docs(inputs[qid], targets[qid, variant], recall, prompts,
                                                use_gold=arm == "DG", gold=gold[qid] if arm == "DG" else None)
            assert next(consumed, None) is None
            policies[key] = docs
            tid = f"{qid}__rep1"
            save(out / arm / tid / f"{variant}.json", [docs, ledger_calls])
            dump_lines(out / arm / tid / f"{variant}.calls.jsonl", replies)
        chain_tasks = []
        slot = 0
        for qid in ordered:
            for variant in "ab":
                for arm, doc_arm, mode in (("V16", "D", "open"), ("V16G", "DG", "open"), ("V16GQ", "DG", "query")):
                    server = slot % len(clients)
                    slot += 1
                    chain_tasks.append(pools[server].submit(run_chain, arm, qid, variant, server,
                                                           policies[doc_arm, qid, variant], mode))
        for future in as_completed(chain_tasks):
            future.result()
    progress()
    assert completed >= required and stats["T"]["T"]["logical"] == stats["W2"]["W2"]["logical"] == 212
    calls = sum(c["calls"] for kinds in stats.values() for c in kinds.values())
    summary = dict(trajectories=10, stages=106, counts=stats, request_seconds=round(monotonic() - start, 2),
                   reused_attempts=reused, actual_new_attempts=calls - reused, baseline_without_v=required,
                   service_job=job, previous_step="201443.9")
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:7]), sys.argv[7])


