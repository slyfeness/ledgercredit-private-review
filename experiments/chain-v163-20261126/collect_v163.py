"""Run the frozen v16.3 voting ledger, preserving each individual receipt."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from threading import Lock
from time import monotonic

from collect_sage import usable_conditions
from collect_v16 import GOLD_FIELD, dump_lines, input_keys, request_wire, tally
from collect_v161 import response_error
import ledger_v163 as ledger
from v14_runner import dump, endpoints, read, save


GROUPS = ("BCP10", "SAGE7", "DSW7", "V31")
EXPECTED = dict(BCP10=(10, 106, 270), SAGE7=(7, 59, 300), DSW7=(7, 74, 206), V31=(26, 324, 748))
KINDS = ("Q0", "T", "DG", "Q", "V")
VOTED = ("T", "Q")
BASE_SEED = 2026112004


def make_sample_wire(prompt, body, variant, sample):
    assert variant in "ab" and sample in (0, 1, 2)
    wire = request_wire(prompt, body)
    if sample:
        wire.update(temperature=0.7, seed=BASE_SEED + sample + (10 if variant == "b" else 0))
    return wire


def guard(kind, body, gold, sample):
    assert kind in KINDS and (kind in VOTED or sample == 0)
    if kind == "DG":
        assert isinstance(gold, str) and gold and body.get(GOLD_FIELD) == gold
    else:
        assert not {GOLD_FIELD, "answer_relation"}.intersection(input_keys(body))
    if kind == "Q0":
        assert set(body) == {"题目原文"}


def attempt_error(kind, receipt):
    error = response_error(receipt)
    return "conditions_unusable" if error is None and kind == "Q0" and usable_conditions(receipt["parsed"]) is None else error


def needs_retry(kind, first):
    return first["finish_reason"] == "length" or (kind == "Q0" and attempt_error(kind, first) is not None)


class Caller:
    def __init__(self, folder, variant, gold, client, report):
        self.folder, self.variant, self.gold, self.client, self.report = folder, variant, gold, client, report
        self.rows = []

    def __call__(self, kind, prompt, body, sample=0):
        guard(kind, body, self.gold, sample)
        wire = make_sample_wire(prompt, body, self.variant, sample)
        path = self.folder / f"{len(self.rows) + 1:05}.json"
        if path.is_file():
            row = read(path)
            assert row["kind"] == kind and row["sample"] == sample and all(r["request"] == wire for r in row["receipts"])
        else:
            first = self.client.complete(wire)
            receipts = [first]
            if needs_retry(kind, first):
                receipts.append(self.client.complete(wire))
            last = receipts[-1]
            error = attempt_error(kind, last)
            row = dict(kind=kind, sample=sample, user_content=wire["messages"][1]["content"],
                       raw_output=last["raw_response"], parsed=last["parsed"] if error is None else None,
                       parsed_success=isinstance(last["parsed"], dict), passed=error is None, error=error,
                       retried=len(receipts) == 2, receipts=receipts)
            save(path, row)
        self.rows.append(row)
        self.report(kind, row)
        return row["parsed"]


def materials(root, reference, previous, manifest):
    inputs = read(root / "INPUTS_v163.internal.json")
    gold = read(root / "GOLD_v163.internal.json")
    assert set(inputs) == set(gold) == set(GROUPS)
    assert len(manifest["v16_cache_hashes"]) == 40
    for filename, expected in manifest["v16_cache_hashes"].items():
        assert sha256((previous / filename).read_bytes()).hexdigest() == expected
    for group in GROUPS:
        cases = inputs[group]
        assert set(cases) == set(gold[group])
        assert all(re.fullmatch(r"[A-Za-z0-9_]+", key) for key in cases)
        assert all(isinstance(s, str) and s for s in gold[group].values())
        assert (len(cases), sum(len(row["steps"]) for row in cases.values()),
                sum(d["status"] == "新" for row in cases.values() for step in row["steps"] for d in step["docs"])) == EXPECTED[group]
        for row in cases.values():
            assert [step["step"] for step in row["steps"]] == list(range(1, len(row["steps"]) + 1))
            assert (row["conditions"] is None) == (group == "DSW7")
    prompts = ledger.load_prompts(str(reference))
    prompts["Q0"] = (reference / "prompt_v131_Q0.txt").read_text(encoding="utf-8")
    return inputs, gold, prompts


def low_confidence(target, chain):
    flags = Counter(T=0, Q=0)
    flags["T"] = sum((row["raw"] or {}).get("_low_conf") is True for row in target.values())
    flags["Q"] = sum((row["calls"]["Q"]["raw"] or {}).get("_low_conf_bet") is True for row in chain)
    return flags


def main(control, work, previous, service, job):
    manifest = read(work / "PREFLIGHT.json")
    assert manifest["training_only"] == 50
    inputs, gold, prompts = materials(work, control / "reference", previous, manifest)
    clients = endpoints(service, job)
    output = work / "results_v163"
    stats = {group: {kind: Counter() for kind in KINDS} for group in GROUPS}
    errors = {group: Counter() for group in GROUPS}
    majority = {group: Counter(T=0, Q=0) for group in GROUPS}
    completed = Counter({group: 0 for group in GROUPS})
    skipped = []
    start = monotonic()
    done = 0
    lock = Lock()

    def progress():
        state = dict(done=done, completed=dict(completed), counts=stats, seconds=round(monotonic() - start, 2))
        save(work / "PROGRESS.json", state)
        print(dump(state), flush=True)

    def caller(group, qid, variant, area, server):
        def report(kind, row):
            nonlocal done
            with lock:
                tally(stats[group][kind], row)
                if row["error"]:
                    errors[group][kind + " " + row["error"]] += 1
                done += 1
                if done == 1 or done % 100 == 0:
                    progress()

        return Caller(work / "receipts" / group / qid / variant / area, variant, gold[group][qid],
                      clients[server], report)

    def q0(qid, server):
        group = "DSW7"
        call = caller(group, qid, "a", "Q0", server)
        raw = call("Q0", prompts["Q0"], {"题目原文": inputs[group][qid]["question"]})
        save(output / group / qid / "Q0.json", call.rows[0])
        return usable_conditions(raw)

    def target(group, qid, variant, server):
        call = caller(group, qid, variant, "T", server)
        t = ledger.run_targets(inputs[group][qid], ledger.make_voting_judge(call, n=3), prompts)
        save(output / group / qid / f"T_{variant}.json", t)
        return t, call.rows

    def ask_doc(group, qid, variant, index, packet, server):
        call = caller(group, qid, variant, f"DG/{index:04}", server)
        raw = ledger.make_voting_judge(call, n=3)(*packet)
        return raw, call.rows[0]

    def chain(group, qid, variant, server, targets, docs, earlier):
        call = caller(group, qid, variant, "CHAIN", server)
        rows = ledger.run_chain(inputs[group][qid], targets, docs, ledger.make_voting_judge(call, n=3),
                                prompts, mode="query", gold=gold[group][qid])
        dump_lines(output / group / qid / f"CHAIN_{variant}.jsonl", rows)
        dump_lines(output / group / qid / f"calls_{variant}.jsonl", earlier + call.rows)
        with lock:
            majority[group].update(low_confidence(targets, rows))
            completed[group] += 1

    def wave(pools, groups):
        target_tasks = {}
        ordered = sorted(((group, qid) for group in groups for qid in inputs[group]
                          if group != "DSW7" or qid not in skipped),
                         key=lambda k: len(inputs[k[0]][k[1]]["steps"]), reverse=True)
        for index, (group, qid) in enumerate(ordered):
            server = index % len(pools)
            for variant in "ab":
                task = pools[server].submit(target, group, qid, variant, server)
                target_tasks[task] = group, qid, variant, server
        chain_tasks, doc_streams = [], []
        offset = 0
        for task in as_completed(target_tasks):
            group, qid, variant, server = target_tasks[task]
            t, raw_t = task.result()
            if group == "BCP10":
                _, docs = ledger.load_v16_shared(str(previous / "results_v16"), qid, variant, gold_docs=True)
                assert set(docs) == set(t)
                chain_tasks.append(pools[server].submit(chain, group, qid, variant, server, t, docs, raw_t))
                continue

            # With frozen T and no ledger inputs, the driver can enumerate every DG request before any document is sent.
            plan = []
            ledger.run_docs(inputs[group][qid], t, ledger.make_voting_judge(lambda *a, **kw: plan.append(a), n=3),
                            prompts, use_gold=True, gold=gold[group][qid])
            futures = []
            for index, packet in enumerate(plan):
                replica = offset % len(pools)
                offset += 1
                futures.append(pools[replica].submit(ask_doc, group, qid, variant, index, packet, replica))
            doc_streams.append((group, qid, variant, server, t, raw_t, plan, futures))

        for group, qid, variant, server, t, raw_t, plan, futures in doc_streams:
            responses = iter(zip(plan, (f.result() for f in futures), strict=True))
            raw_d = []

            def restore(kind, prompt, body, sample=0):
                packet, (parsed, row) = next(responses)
                assert packet == (kind, prompt, body) and sample == 0
                raw_d.append(row)
                return parsed

            docs, dcalls = ledger.run_docs(inputs[group][qid], t, ledger.make_voting_judge(restore, n=3), prompts,
                                          use_gold=True, gold=gold[group][qid])
            assert next(responses, None) is None
            save(output / group / qid / f"D_{variant}.json", [docs, dcalls])
            chain_tasks.append(pools[server].submit(chain, group, qid, variant, server, t, docs, raw_t + raw_d))
        for task in as_completed(chain_tasks):
            task.result()
        progress()

    with ExitStack() as stack:
        pools = [stack.enter_context(ThreadPoolExecutor(max_workers=8)) for _ in clients]
        wave(pools, ("BCP10", "SAGE7"))
        q0_tasks = {key: pools[index % len(pools)].submit(q0, key, index % len(pools))
                    for index, key in enumerate(inputs["DSW7"])}
        for key, task in q0_tasks.items():
            conditions = task.result()
            if conditions is None:
                skipped.append(key)
            else:
                inputs["DSW7"][key]["conditions"] = conditions
        wave(pools, ("DSW7", "V31"))
    for group in GROUPS:
        rows = [row for q, row in inputs[group].items() if group != "DSW7" or q not in skipped]
        assert completed[group] == len(rows) * 2
        assert stats[group]["T"]["logical"] == stats[group]["Q"]["logical"] == 6 * sum(len(row["steps"]) for row in rows)
    summary = dict(counts=stats, completed=dict(completed), no_majority=majority, unjudged_reasons=errors,
                   skipped_dsw=skipped, request_seconds=round(monotonic() - start, 2), service_job=job)
    save(work / "SUMMARY.json", summary)
    print(dump(summary), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:5]), sys.argv[5])
