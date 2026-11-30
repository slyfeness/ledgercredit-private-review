"""Frozen six-trajectory run with checkpointed Judge receipts."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from threading import Lock
from time import monotonic
import sys

from collect_v16 import input_keys, request_wire, dump_lines
from collect_v161 import response_error
from v14_runner import endpoints, read, save
from ledger_v17 import GOLD_KEY, run_chain
from isolated_v17 import FIXTURES, material, run_isolated

BCP = ("18", "183", "202", "270")
SAGE = ("SAGE_EXISTING_BATCH02__SAGEE_0036", "SAGE_NEW1000_BATCH03__SAGEN_0091")
ARMS = {"V17D": BCP + SAGE, "V17DG": BCP}
KINDS = ("T", "D", "DG", "Q", "V")


class Caller:
    def __init__(self, folder, client, gold, report):
        self.folder, self.client, self.gold, self.report = folder, client, gold, report

    def __call__(self, kind, prompt, body, receipt_key):
        assert kind in KINDS
        keys = set(input_keys(body))
        assert "answer_relation" not in keys
        assert (kind == "DG") == (GOLD_KEY in keys)
        if kind == "DG":
            assert body[GOLD_KEY] == self.gold and self.gold
        request = request_wire(prompt, body)
        path = self.folder / (receipt_key + ".json")
        if path.is_file():
            row = read(path)
            assert row["kind"] == kind and all(r["request"] == request for r in row["attempts"])
        else:
            attempts = [self.client.complete(request)]
            if attempts[0]["finish_reason"] == "length":
                attempts.append(self.client.complete(request))
            last = attempts[-1]
            error = response_error(last)
            row = dict(kind=kind, attempts=attempts, error=error,
                       parsed=last["parsed"] if error is None else None)
            save(path, row)
        self.report(kind, row)
        return row["parsed"]


def materials(project, control):
    v16 = project / "chain-v16-20261126-four-arm"
    sage = project / "chain-generality-v16-20261126"
    bcp_inputs = read(v16 / "INPUTS_v16.internal.json")
    sage_inputs = read(sage / "INPUTS_SAGE_v16.internal.json")
    v16_gold = read(v16 / "GOLD_v16.internal.json")
    gold = {qid: v16_gold[qid] for qid in BCP}
    inputs = {qid: bcp_inputs[qid] for qid in BCP}
    for qid in SAGE:
        q0 = read(sage / "results_sage" / "Q0" / (qid + ".json"))["parsed"]
        archived = sage_inputs[qid]["conditions"]
        assert archived is None or archived == q0["conditions"]
        inputs[qid] = sage_inputs[qid] | dict(conditions=q0["conditions"], answer_type=q0.get("answer_type"))
    assert sum(len(inputs[q]["steps"]) for q in BCP) == 49
    assert sum(len(inputs[q]["steps"]) for q in SAGE) == 17
    assert all(sum(c["id"] == "A" for c in case["conditions"]) == 1 for case in inputs.values())
    assert all([r["step"] for r in case["steps"]] == list(range(1, len(case["steps"]) + 1)) for case in inputs.values())
    for query, step in FIXTURES:
        material(inputs[query], query, step)
    prompts = {k: (control / f"prompt_v17_{k}.txt").read_text(encoding="utf-8") for k in ("T", "D", "DG", "Q")}
    prompts["V"] = (control.parent / "chain-v16-four.rztlUC/reference/prompt_v16_V.txt").read_text(encoding="utf-8")
    return inputs, gold, prompts


def main(control, work, service, job):
    inputs, gold, prompts = materials(work.parent, control)
    clients = endpoints(service, job)
    lock, start = Lock(), monotonic()
    counts = {arm: {kind: Counter() for kind in KINDS} for arm in (*ARMS, "isolated")}
    completed = Counter()
    calls = 0

    def snapshot():
        return dict(calls=calls, completed=completed, counts=counts,
                    seconds=round(monotonic() - start, 2), job=job)

    def report(arm, kind, record):
        nonlocal calls
        with lock:
            counts[arm][kind].update(logical=1, requests=len(record["attempts"]),
                                     unjudged=int(record["error"] is not None),
                                     truncated=sum(a["finish_reason"] == "length" for a in record["attempts"]))
            calls += len(record["attempts"])
            if calls == 1 or calls % 50 < len(record["attempts"]):
                save(work / "PROGRESS.json", snapshot())

    def task(arm, qid, v, server, step=None):
        case = inputs[qid]
        reference = gold[qid] if arm == "V17DG" else None
        address = f"{qid}/{v}" if step is None else f"{qid}/{step}/{v}"
        client, d_pool = clients[server], doc_pool[server]
        judge = Caller(work / "receipts" / arm / address, client, reference,
                       lambda kind, r: report(arm, kind, r))
        if step is not None:
            result = run_isolated(case, qid, step, judge, prompts)
            save(work / "results" / arm / (address + ".json"), result)
        else:
            rows = run_chain(case, judge, prompts, gold=reference, pool=d_pool)
            assert len(rows) == len(case["steps"])
            dump_lines(work / "results" / arm / (address + ".jsonl"), rows)
        with lock:
            completed[arm] += 1
            save(work / "PROGRESS.json", snapshot())

    with ExitStack() as stack:
        doc_pool = [stack.enter_context(ThreadPoolExecutor(max_workers=12)) for _ in clients]
        chains = [stack.enter_context(ThreadPoolExecutor(max_workers=6)) for _ in clients]
        futures = []
        for i, (qid, step) in enumerate(FIXTURES):
            server = i % 4
            for v in "ab":
                futures.append(chains[server].submit(task, "isolated", qid, v, server, step))
        ordered = sorted(((arm, q) for arm, names in ARMS.items() for q in names),
                         key=lambda item: len(inputs[item[1]]["steps"]), reverse=True)
        for i, (arm, qid) in enumerate(ordered):
            server = i % 4
            for v in "ab":
                futures.append(chains[server].submit(task, arm, qid, v, server))
        for future in as_completed(futures):
            future.result()
    assert completed == {"V17D": 12, "V17DG": 8, "isolated": 12}
    summary = snapshot() | dict(input_stages={"BCP": 49, "SAGE": 17},
                                prompt_sha256={kind: sha256(text.encode("utf-8")).hexdigest()
                                               for kind, text in prompts.items()})
    save(work / "SUMMARY.json", summary)


if __name__ == "__main__":
    if sys.argv[1] == "--preflight":
        inputs, _, _ = materials(Path(sys.argv[3]).parent, Path(sys.argv[2]))
        print(f"Frozen inputs, Q0 and isolated quotes verified for {len(inputs)} trajectories.")
    else:
        main(*(Path(value) for value in sys.argv[1:4]), sys.argv[4])

