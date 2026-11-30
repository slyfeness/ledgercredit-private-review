"""Rebuild both v16.2 arms from the stored requests and responses."""
from collections import Counter
import json
from pathlib import Path

from collect_v162 import ARMS, KINDS, QUESTIONS, guard, request_wire, response_error, sources, tally
import ledger_v162 as ledger
from v14_runner import dump, read, save, write


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results_v162"
V16 = ROOT.parent / "chain-v16-20261126"
manifest = read(ROOT / "PREFLIGHT.json")
summary = read(ROOT / "SUMMARY.json")
inputs, reuse, prompts = sources(manifest, V16, V16 / "reference", ROOT / "reference")
expected = {OUT / arm / f"{qid}__rep1" / f"{variant}{suffix}"
            for arm in ARMS for qid in QUESTIONS for variant in "ab" for suffix in (".jsonl", ".calls.jsonl")}
assert expected == {path for path in OUT.rglob("*") if path.is_file()}
counts = {arm: {kind: Counter() for kind in KINDS} for arm in ARMS}
errors = {arm: Counter() for arm in ARMS}
exact_attempts = 0
passed_with_null_or_empty = 0


def row_list(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


class Replay:
    def __init__(self, arm, raw):
        self.arm, self.raw = arm, iter(raw)

    def __call__(self, kind, prompt, body):
        global exact_attempts, passed_with_null_or_empty
        guard(kind, body)
        row = next(self.raw)
        wire = request_wire(prompt, body)
        assert row["kind"] == kind and row["user_content"] == wire["messages"][1]["content"]
        receipts = row["receipts"]
        assert len(receipts) == 1 + (receipts[0]["finish_reason"] == "length")
        assert row["retried"] is (len(receipts) == 2)
        assert all(r["request"] == wire and r["elapsed_seconds"] >= 0 and "output_tokens" in r for r in receipts)
        last = receipts[-1]
        error = response_error(last)
        assert row["parsed_success"] is isinstance(last["parsed"], dict)
        assert row["raw_output"] == last["raw_response"] and row["error"] == error
        assert row["passed"] is (error is None)
        assert row["parsed"] == (last["parsed"] if error is None else None)
        if error:
            errors[self.arm][kind + " " + error] += 1
        elif any(value is None or value == "" for value in row["parsed"].values()):
            passed_with_null_or_empty += 1
        exact_attempts += len(receipts)
        tally(counts[self.arm][kind], row)
        return row["parsed"]

    def assert_exhausted(self):
        assert next(self.raw, None) is None


passes = 0
for arm, doc_arm in ARMS.items():
    for qid in QUESTIONS:
        for variant in "ab":
            folder = OUT / arm / f"{qid}__rep1"
            log = Replay(arm, row_list(folder / f"{variant}.calls.jsonl"))
            targets, docs = reuse[qid, variant]
            recreated = ledger.run_chain(inputs[qid], targets, docs[doc_arm], log, prompts, mode="query")
            log.assert_exhausted()
            assert recreated == row_list(folder / f"{variant}.jsonl")
            passes += 1
assert manifest["training_only"] == summary["trajectories"] == 10
assert manifest["paired_stages"] == summary["stages"] == 106
assert passes == summary["passes_completed"] == 40 and len(expected) == 80
assert counts == summary["counts"] and errors == summary["unjudged_reasons"]
assert all(counts[arm]["Q"]["logical"] == 212 for arm in ARMS)
assert exact_attempts == sum(c.get("calls", 0) for group in counts.values() for c in group.values())
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v162", "COMPLETED"] and slurm[4] == "0:0"
verified = dict(files=len(expected), trajectories=10, passes=passes, exact_attempts=exact_attempts, matched_v16_files=60,
                passed_with_null_or_empty=passed_with_null_or_empty, only_q_and_v=True,
                no_reference_answer_field=True, exact_frozen_replay=True, unjudged_reasons=errors)
save(ROOT / "VERIFIED.json", verified)
lines = [
    "# v16.2 Q、V 采集", "",
    f"10 条训练轨迹，106 步，两个方案各跑两遍。Slurm `{slurm[0]}` 正常退出。"
    f"请求和导出墙钟 {summary['request_seconds']:.2f} 秒，共 {exact_attempts:,} 次请求。",
    "",
    "| 方案 | kind | 实际调用 | 未判 | 截断 |", "|---|---|---:|---:|---:|",
]
for arm in ARMS:
    for kind in KINDS:
        c = counts[arm][kind]
        lines.append(f"| {arm} | {kind} | {c.get('calls', 0)} | {c.get('unjudged', 0)} | {c.get('truncated', 0)} |")
lines += [
    "",
    f"两个方案分别复用 v16 对应遍的 T 与 D∪DG（V162M），以及 T 与 DG（V162GQ）。复用来源提交 `{manifest['v16_commit']}`。"
    "回放逐条核对了请求和冻结驱动产物，使用的请求 kind 为 Q、V，显式参考答案字段为 0。",
    "响应解析为 JSON 对象后原样交给冻结驱动。本轮保留了"
    f" {passed_with_null_or_empty} 条含顶层 null 或空串字段的成功响应。",
]
if any(errors.values()):
    for arm, reasons in errors.items():
        for reason, count in sorted(reasons.items()):
            lines.append(f"- {arm} 未判 `{reason}` {count} 次")
else:
    lines.extend(["", "未判为 0。"])
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(verified))
