"""Run the frozen v16.1 query driver with a JSON-object-only Judge client."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import sys
from threading import Lock
from time import monotonic

from collect_v16 import GOLD_FIELD, dump_lines, input_keys, request_wire, tally
from collect_v151 import QUESTIONS
import ledger_v161 as ledger
from v14_runner import dump, endpoints, read, save


ARMS = {"V161GQ": "DG", "V161Q": "D"}
KINDS = ("Q", "V")


def guard(kind, body):
    assert kind in KINDS
    assert not {GOLD_FIELD, "answer_relation"}.intersection(input_keys(body))


def response_error(receipt):
    if receipt["finish_reason"] == "length":
        return "output_truncated"
    if isinstance(receipt["parsed"], dict):
        return None
    return receipt["error"] or "json_not_object"


class Caller:
    def __init__(self, folder, client, report):
        self.folder, self.client, self.report = folder, client, report
        self.rows = []

    def __call__(self, kind, prompt, body):
        guard(kind, body)
        wire = request_wire(prompt, body)
        path = self.folder / f"{len(self.rows) + 1:04}.json"
        if path.is_file():
            row = read(path)
            assert row["kind"] == kind and all(r["request"] == wire for r in row["receipts"])
        else:
            first = self.client.complete(wire)
            receipts = [first]
            if first["finish_reason"] == "length":
                receipts.append(self.client.complete(wire))
            last = receipts[-1]
            error = response_error(last)
            row = dict(kind=kind, user_content=wire["messages"][1]["content"], raw_output=last["raw_response"],
                       parsed=last["parsed"] if error is None else None,
                       parsed_success=isinstance(last["parsed"], dict), passed=error is None, error=error,
                       retried=len(receipts) == 2, receipts=receipts)
            save(path, row)
        self.rows.append(row)
        self.report(kind, row)
        return row["parsed"]


def sources(baseline, previous_data, previous_ref, reference):
    for root, field in ((previous_data, "v16_files"), (previous_ref, "v16_prompts")):
        for name, expected in baseline[field].items():
            assert sha256((root / name).read_bytes()).hexdigest() == expected, name
    inputs = read(previous_data / "INPUTS_v16.internal.json")
    prompts = ledger.load_prompts(str(reference), str(previous_ref))
    shared = {}
    assert set(inputs) == set(QUESTIONS)
    assert len(baseline["v16_files"]) == 61
    for qid in QUESTIONS:
        stages = [row["step"] for row in inputs[qid]["steps"]]
        for variant in "ab":
            result_path = str(previous_data / "results_v16")
            t, dg = ledger.load_v16_shared(result_path, qid, variant, gold_docs=True)
            t_again, d = ledger.load_v16_shared(result_path, qid, variant, gold_docs=False)
            assert t == t_again
            assert sorted(t) == sorted(d) == sorted(dg) == stages == list(range(1, len(stages) + 1))
            shared[qid, variant] = t, {"D": d, "DG": dg}
    assert sum(len(inp["steps"]) for inp in inputs.values()) == 106
    return inputs, shared, prompts


def main(control, work, previous_data, previous_ref, service, job):
    manifest = read(work / "PREFLIGHT.json")
    assert manifest["training_only"] == 10
    inputs, shared, prompts = sources(manifest, previous_data, previous_ref, control / "reference")
    clients = endpoints(service, job)
    counts = {arm: {kind: Counter() for kind in KINDS} for arm in ARMS}
    errors = {arm: Counter() for arm in ARMS}
    start = monotonic()
    lock = Lock()
    finished = 0
    calls = 0

    def progress():
        state = dict(done=calls, base_q_calls=424, passes_completed=finished, counts=counts,
                     seconds=round(monotonic() - start, 2))
        save(work / "PROGRESS.json", state)
        print(dump(state), flush=True)

    def run(arm, qid, variant, server):
        nonlocal calls, finished
        tid = qid + "__rep1"
        output = work / "results_v161" / arm / tid

        def report(kind, row):
            nonlocal calls
            with lock:
                tally(counts[arm][kind], row)
                if row["error"]:
                    errors[arm][kind + " " + row["error"]] += 1
                calls += 1
                if calls == 1 or calls % 25 == 0:
                    progress()

        judge = Caller(work / "receipts" / arm / tid / variant, clients[server], report)
        targets, document = shared[qid, variant]
        rows = ledger.run_chain(inputs[qid], targets, document[ARMS[arm]], judge, prompts, mode="query")
        assert [row["step"] for row in rows] == [row["step"] for row in inputs[qid]["steps"]]
        dump_lines(output / f"{variant}.jsonl", rows)
        dump_lines(output / f"{variant}.calls.jsonl", judge.rows)
        with lock:
            finished += 1

    ordered = sorted(QUESTIONS, key=lambda q: len(inputs[q]["steps"]), reverse=True)
    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        futures = []
        for index, (qid, arm) in enumerate((q, arm) for q in ordered for arm in ARMS):
            server = index % len(clients)
            futures.extend(pools[server].submit(run, arm, qid, v, server) for v in "ab")
        for future in as_completed(futures):
            future.result()
    progress()
    assert all(counts[arm]["Q"]["logical"] == 212 for arm in ARMS) and finished == 40
    summary = dict(counts=counts, unjudged_reasons=errors, trajectories=10, stages=106, passes_completed=finished,
                   request_seconds=round(monotonic() - start, 2), service_job=job)
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(value) for value in sys.argv[1:6]), sys.argv[6])
