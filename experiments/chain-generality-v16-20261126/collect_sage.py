"""Run the frozen v16.2 query ledger on the seven supplied SAGE trajectories."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from threading import Lock
from time import monotonic

from collect_v16 import GOLD_FIELD, dump_lines, input_keys, request_wire, tally
from collect_v161 import response_error
import ledger_v162 as ledger
from v14_runner import dump, endpoints, read, save


SAMPLE = ("PILOT200_BATCH01__MS200_108", "SAGE_EXISTING_BATCH02__SAGEE_0036",
          "SAGE_EXISTING_BATCH02__SAGEE_0234", "SAGE_NEW1000_BATCH03__SAGEN_0091",
          "SAGE_EXISTING_BATCH02__SAGEE_0487", "SAGE_NEW1000_BATCH03__SAGEN_0162",
          "SAGE_EXISTING_BATCH02__SAGEE_0077")
KINDS = ("Q0", "T", "D", "Q", "V")


def assert_input(kind, body):
    assert kind in KINDS and not {GOLD_FIELD, "answer_relation"}.intersection(input_keys(body))
    if kind == "Q0":
        assert set(body) == {"题目原文"}


def usable_conditions(parsed):
    rows = parsed.get("conditions") if isinstance(parsed, dict) else None
    if isinstance(rows, list) and rows and all(isinstance(row, dict) and isinstance(row.get("id"), str)
                                               and row["id"].strip() for row in rows):
        return rows
    return None


def attempt_error(kind, receipt):
    error = response_error(receipt)
    return "conditions_unusable" if error is None and kind == "Q0" and usable_conditions(receipt["parsed"]) is None else error


def needs_retry(kind, first):
    return first["finish_reason"] == "length" or (kind == "Q0" and attempt_error(kind, first) is not None)


class Judge:
    def __init__(self, folder, client, report):
        self.folder, self.client, self.report = folder, client, report
        self.rows = []

    def __call__(self, kind, prompt, body):
        assert_input(kind, body)
        wire = request_wire(prompt, body)
        path = self.folder / f"{len(self.rows) + 1:04}.json"
        if path.is_file():
            row = read(path)
            assert row["kind"] == kind and all(r["request"] == wire for r in row["receipts"])
        else:
            first = self.client.complete(wire)
            receipts = [first]
            if needs_retry(kind, first):
                receipts.append(self.client.complete(wire))
            last = receipts[-1]
            error = attempt_error(kind, last)
            row = dict(kind=kind, user_content=wire["messages"][1]["content"], raw_output=last["raw_response"],
                       parsed=last["parsed"] if error is None else None, parsed_success=isinstance(last["parsed"], dict),
                       passed=error is None, error=error, retried=len(receipts) == 2, receipts=receipts)
            save(path, row)
        self.rows.append(row)
        self.report(kind, row)
        return row["parsed"]


def load_material(data, reference):
    inputs = read(data)
    assert set(inputs) == set(SAMPLE)
    prompts = {k: (reference / f"prompt_v16_{k}.txt").read_text(encoding="utf-8") for k in ("T", "D", "V")}
    prompts["Q"] = (reference / "prompt_v162_Q.txt").read_text(encoding="utf-8")
    prompts["Q0"] = (reference / "prompt_v131_Q0.txt").read_text(encoding="utf-8")
    assert sum(len(i["steps"]) for i in inputs.values()) == 59
    assert sum(d["status"] == "新" for i in inputs.values() for s in i["steps"] for d in s["docs"]) == 300
    for inp in inputs.values():
        steps = inp["steps"]
        assert [s["step"] for s in steps] == list(range(1, len(steps) + 1))
    return inputs, prompts


def main(control, work, service, job):
    inputs, prompts = load_material(work / "INPUTS_SAGE_v16.internal.json", control / "reference")
    clients = endpoints(service, job)
    output = work / "results_sage"
    counts = {kind: Counter() for kind in KINDS}
    failures = Counter()
    start = monotonic()
    done = 0
    lock = Lock()
    skipped = []

    def report(kind, row):
        nonlocal done
        with lock:
            tally(counts[kind], row)
            if row["error"]:
                failures[kind + " " + row["error"]] += 1
            done += 1
            if done == 1 or done % 25 == 0:
                state = dict(done=done, counts=counts, seconds=round(monotonic() - start, 2))
                save(work / "PROGRESS.json", state)
                print(dump(state), flush=True)

    def invoke(phase, question, variant, server, packets):
        folder = work / "receipts" / phase / question / variant
        judge = Judge(folder, clients[server], report)
        result = judge(*packets)
        return result, judge.rows[0]

    def run_targets(question, variant, server):
        judge = Judge(work / "receipts" / "T" / question / variant, clients[server], report)
        targets = ledger.run_targets(inputs[question], judge, prompts)
        save(output / "T" / question / f"{variant}.json", targets)
        dump_lines(output / "T" / question / f"{variant}.calls.jsonl", judge.rows)
        return targets

    def run_chain(question, variant, server, targets, documents):
        judge = Judge(work / "receipts" / "CHAIN" / question / variant, clients[server], report)
        rows = ledger.run_chain(inputs[question], targets, documents, judge, prompts, mode="query")
        assert len(rows) == len(inputs[question]["steps"])
        dump_lines(output / "CHAIN" / question / f"{variant}.jsonl", rows)
        dump_lines(output / "CHAIN" / question / f"{variant}.calls.jsonl", judge.rows)

    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        q0 = {}
        for index, question in enumerate(SAMPLE):
            server = index % len(clients)
            request = ("Q0", prompts["Q0"], {"题目原文": inputs[question]["question"]})
            q0[question] = pools[server].submit(invoke, "Q0", question, "shared", server, request)
        target_tasks = {}
        for index, (question, future) in enumerate(q0.items()):
            raw, record = future.result()
            save(output / "Q0" / f"{question}.json", record)
            if raw is None:
                skipped.append(question)
                continue
            inputs[question]["conditions"] = usable_conditions(raw)
            server = index % len(clients)
            for variant in "ab":
                target_tasks[question, variant] = pools[server].submit(run_targets, question, variant, server)

        targets, planned, document_tasks = {}, {}, {}
        offset = 0
        for (question, variant), task in target_tasks.items():
            pair = question, variant
            targets[pair] = task.result()
            packets = []
            ledger.run_docs(inputs[question], targets[pair], lambda *args: packets.append(args), prompts)
            planned[pair] = packets
            queued = []
            for index, packet in enumerate(packets, 1):
                server = offset % len(clients)
                offset += 1
                queued.append(pools[server].submit(invoke, "D", question, f"{variant}/{index:04}", server, packet))
            document_tasks[pair] = queued

        chains = []
        for index, ((question, variant), tasks) in enumerate(document_tasks.items()):
            pair = question, variant
            consumed = iter(zip(planned[pair], (task.result() for task in tasks), strict=True))
            recorded = []

            def restore(kind, prompt, body):
                request, (raw, row) = next(consumed)
                assert request == (kind, prompt, body)
                recorded.append(row)
                return raw

            docs, calls = ledger.run_docs(inputs[question], targets[pair], restore, prompts)
            assert next(consumed, None) is None
            save(output / "D" / question / f"{variant}.json", [docs, calls])
            dump_lines(output / "D" / question / f"{variant}.calls.jsonl", recorded)
            server = index % len(clients)
            chains.append(pools[server].submit(run_chain, question, variant, server, targets[pair], docs))
        for task in as_completed(chains):
            task.result()
    active = [k for k in SAMPLE if k not in skipped]
    expected_steps = 2 * sum(len(inputs[k]["steps"]) for k in active)
    expected_docs = 2 * sum(d["status"] == "新" for k in active for st in inputs[k]["steps"] for d in st["docs"])
    assert counts["Q0"]["logical"] == 7 and counts["T"]["logical"] == counts["Q"]["logical"] == expected_steps
    assert counts["D"]["logical"] == expected_docs and len(chains) == 2 * len(active)
    summary = dict(counts=counts, unjudged_reasons=failures, active=len(active), skipped=skipped,
                   passes_completed=len(chains), request_seconds=round(monotonic() - start, 2), service_job=job)
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:4]), sys.argv[4])
