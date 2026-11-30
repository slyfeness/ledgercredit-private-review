"""Replay the frozen driver with stored replies, without another Judge request."""
from collections import Counter
import json
from pathlib import Path

from collect_v151 import QUESTIONS, request_wire as writer_wire, valid_shape as writer_shape
from collect_v16 import GOLD_FIELD, TYPES, guard, input_keys, materials, request_wire, response_status, tally
import ledger_v16 as ledger
from v14_runner import dump, read, save, write


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results_v16"
PRIOR = ROOT.parent / "chain-v151-20261126"
baseline = read(ROOT / "PREFLIGHT.json")
summary = read(ROOT / "SUMMARY.json")
inputs, gold, writers, writer_prompt, sizes = materials(
    ROOT / "INPUTS_v16.internal.json", ROOT / "GOLD_v16.internal.json", PRIOR / "INPUTS_v151.internal.json",
    PRIOR / "reference/prompt_v151_W.txt", baseline)
prompts = ledger.load_prompts(str(ROOT / "reference"))
counts = {arm: {kind: Counter() for kind in kinds} for arm, kinds in (TYPES | {"W2": ("W2",)}).items()}
errors = {arm: Counter() for arm in counts}
drop = {arm: Counter() for arm in ("V16", "V16G", "V16GQ")}
doc_quoting = {arm: Counter(raw=0, kept=0, bad_quote=0, over_cap=0) for arm in ("D", "DG")}
verified = Counter()
files = set()


def read_rows(path):
    files.add(path)
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def read_json(path):
    files.add(path)
    return read(path)


def check_receipts(row, wire):
    receipts = row["receipts"]
    assert row["user_content"] == wire["messages"][1]["content"]
    assert len(receipts) == 1 + (receipts[0]["finish_reason"] == "length")
    assert row["retried"] is (len(receipts) == 2)
    assert all(r["request"] == wire and r["elapsed_seconds"] >= 0 and "output_tokens" in r for r in receipts)
    verified["exact_attempts"] += len(receipts)
    return receipts[-1]


class Replay:
    def __init__(self, arm, path, reference_answer=None):
        self.arm, self.rows, self.reference_answer = arm, read_rows(path), reference_answer
        self.index = 0

    def __call__(self, kind, prompt, body):
        guard(self.arm, kind, body, self.reference_answer)
        row = self.rows[self.index]
        self.index += 1
        assert row["kind"] == kind
        last = check_receipts(row, request_wire(prompt, body))
        error = response_status(kind, last)
        assert row["raw_output"] == last["raw_response"]
        assert row["error"] == error and row["passed"] is (error is None)
        assert row["parsed"] == (last["parsed"] if error is None else None)
        assert row["parsed_success"] is (last["error"] is None and isinstance(last["parsed"], dict))
        if error:
            errors[self.arm][kind + " " + error] += 1
        tally(counts[self.arm][kind], row)
        return row["parsed"]

    def done(self):
        assert self.index == len(self.rows)


for qid in QUESTIONS:
    tid = f"{qid}__rep1"
    inp, expected_gold = inputs[qid], gold[qid]
    writer_pairs = []
    for variant in "ab":
        target_log = Replay("T", OUT / "T" / tid / f"{variant}.calls.jsonl")
        targets = ledger.run_targets(inp, target_log, prompts)
        target_log.done()
        assert json.loads(dump(targets)) == read_json(OUT / "T" / tid / f"{variant}.json")
        docs_by_arm = {}
        for arm in ("D", "DG"):
            with_gold = arm == "DG"
            reference_answer = expected_gold if with_gold else None
            log = Replay(arm, OUT / arm / tid / f"{variant}.calls.jsonl", reference_answer)
            docs_by_arm[arm], doc_calls = ledger.run_docs(inp, targets, log, prompts, use_gold=with_gold,
                                                         gold=reference_answer)
            log.done()
            assert json.loads(dump([docs_by_arm[arm], doc_calls])) == read_json(OUT / arm / tid / f"{variant}.json")
            for stage in inp["steps"]:
                docs = [d for d in stage["docs"] if d["status"] == "新"]
                for doc, d in zip(docs, doc_calls[stage["step"]], strict=True):
                    assert doc["doc"] == d["doc"]
                    facts = (d["raw"] or {}).get("facts", [])
                    bad = sum(not ledger.quoted(f["quote"], doc["text"]) for f in facts)
                    over_cap = max(0, len(facts) - bad - 5)
                    assert d["returned"] == len(facts) == d["kept"] + bad + over_cap
                    doc_quoting[arm].update(raw=len(facts), kept=d["kept"], bad_quote=bad, over_cap=over_cap)
        for arm, doc_arm, mode in (("V16", "D", "open"), ("V16G", "DG", "open"), ("V16GQ", "DG", "query")):
            log = Replay(arm, OUT / arm / tid / f"{variant}.calls.jsonl")
            rebuilt = ledger.run_chain(inp, targets, docs_by_arm[doc_arm], log, prompts,
                                       mode=mode, gold=expected_gold)
            log.done()
            stored = read_rows(OUT / arm / tid / f"{variant}.jsonl")
            assert rebuilt == stored
            for row in stored:
                drop[arm].update(change["dropped"] for change in row["detail"]["dropped"])
        rows = read_rows(OUT / "W2" / tid / f"{variant}.jsonl")
        for row, item in zip(rows, writers[qid], strict=True):
            assert row["step"] == item["step"]
            body = item["user_content"]
            assert not {"answer_relation", GOLD_FIELD}.intersection(input_keys(json.loads(body)))
            last = check_receipts(row, writer_wire(writer_prompt, body))
            passed = last["finish_reason"] != "length" and not last["error"] and writer_shape(last["parsed"])
            assert row["passed"] is passed and row["parsed"] == (last["parsed"] if passed else None)
            if not passed:
                error = "output_truncated" if last["finish_reason"] == "length" else last["error"] or "invalid_schema"
                errors["W2"][error] += 1
            tally(counts["W2"]["W2"], row)
        writer_pairs.append([r["user_content"] for r in rows])
    assert writer_pairs[0] == writer_pairs[1]
assert files == {p for p in OUT.rglob("*") if p.is_file()} and len(files) == 260
assert summary["counts"] == counts
assert counts["D"]["D"]["logical"] == counts["DG"]["DG"]["logical"] == 2 * sizes["new_docs"]
assert all(counts[arm][kind]["logical"] == 212
           for arm, kind in (("V16", "C"), ("V16G", "C"), ("V16GQ", "Q"), ("T", "T"), ("W2", "W2")))
assert summary["reused_attempts"] == counts["T"]["T"]["calls"] + counts["W2"]["W2"]["calls"] == 424
assert verified["exact_attempts"] == summary["actual_new_attempts"] + summary["reused_attempts"]
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v16-four", "COMPLETED"] and slurm[4] == "0:0"
report = dict(files=len(files), exact_attempts=verified["exact_attempts"], gold_only_dg=True,
              exact_frozen_replay=True, independent_a_b_and_shared_t=True, shared_dg=True, counts=counts,
              dropped=drop, document_quotes=doc_quoting, unjudged_reasons=errors)
save(ROOT / "VERIFIED.json", report)

lines = [
    "# v16 拆分建链采集", "",
    f"10 条训练轨迹，106 步，两遍。Slurm `{slurm[0]}` 正常退出。"
    f"四方案版运行墙钟 {summary['request_seconds']:.2f} 秒，共 {verified['exact_attempts']:,} 次请求回执。"
    f"其中新发 {summary['actual_new_attempts']:,} 次，逐字核对后复用 T 和 W2 各 212 次。",
    "",
    "| 方案 | kind | 实际调用 | 未判 | 截断 |", "|---|---|---:|---:|---:|",
]
for arm, kinds in counts.items():
    for kind, c in kinds.items():
        lines.append(f"| {arm} | {kind} | {c['calls']} | {c['unjudged']} | {c['truncated']} |")
lines += [
    "", "同一遍内三个方案共用 T，V16G 和 V16GQ 共用 DG。a、b 各用自己的一套回执。"
    "显式参考答案字段只在 DG。四方案指令更新后取消早版步骤，早版 D、DG、C、V 回执均未纳入本次统计。",
    "",
    "| `detail.dropped` 原因 | V16 | V16G | V16GQ |", "|---|---:|---:|---:|",
]
for reason in sorted(set().union(*(values.keys() for values in drop.values()))):
    lines.append(f"| {reason} | {drop['V16'][reason]} | {drop['V16G'][reason]} | {drop['V16GQ'][reason]} |")
lines.extend([
    "",
    "| 文档抽取 | 原始条数 | 保留 | 原话不符 | 单文档超过 5 条 |", "|---|---:|---:|---:|---:|",
])
for arm, c in doc_quoting.items():
    lines.append(f"| {arm} | {c['raw']} | {c['kept']} | {c['bad_quote']} | {c['over_cap']} |")
lines.extend(["", "文档抽取的原始条数仅统计通过格式校验的响应。先核对引文，其余有效条目中超出上限的单列。"])
for arm, reason in errors.items():
    if reason:
        lines.append(f"- {arm} 未判原因 " + "，".join(f"`{k}` {n}" for k, n in sorted(reason.items())))
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(report))
