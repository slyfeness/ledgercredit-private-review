"""Replay every sample through the frozen vote and ledger code."""
from collections import Counter
import json
from pathlib import Path

from collect_v163 import (GROUPS, KINDS, attempt_error, guard, low_confidence, make_sample_wire, materials,
                          needs_retry, tally, usable_conditions)
import ledger_v163 as ledger
from v14_runner import dump, read, save, write


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results_v163"
V16 = ROOT.parent / "chain-v16-20261126"
manifest, summary = (read(ROOT / name) for name in ("PREFLIGHT.json", "SUMMARY.json"))
inputs, gold, prompts = materials(ROOT, ROOT / "reference", V16, manifest)
counts = {group: {kind: Counter() for kind in KINDS} for group in GROUPS}
errors = {group: Counter() for group in GROUPS}
flags = {group: Counter(T=0, Q=0) for group in GROUPS}
completed = {group: 0 for group in GROUPS}
skipped = []
files = set()


def data(path, *, lines=False):
    files.add(path)
    return [json.loads(line) for line in path.read_bytes().splitlines()] if lines else read(path)


def check(row, kind, prompt, body, sample, group, qid, variant):
    assert prompt == prompts[kind]
    guard(kind, body, gold[group][qid], sample)
    assert row["kind"] == kind and row["sample"] == sample
    wire = make_sample_wire(prompt, body, variant, sample)
    assert row["user_content"] == wire["messages"][1]["content"]
    attempts = row["receipts"]
    assert len(attempts) == 1 + needs_retry(kind, attempts[0]) and row["retried"] is (len(attempts) > 1)
    assert all(r["request"] == wire and r["elapsed_seconds"] >= 0 and "output_tokens" in r for r in attempts)
    last = attempts[-1]
    error = attempt_error(kind, last)
    assert row["raw_output"] == last["raw_response"] and row["parsed_success"] is isinstance(last["parsed"], dict)
    assert row["error"] == error and row["passed"] is (error is None)
    assert row["parsed"] == (last["parsed"] if error is None else None)
    if error:
        errors[group][kind + " " + error] += 1
    tally(counts[group][kind], row)
    return row["parsed"]


class Replay:
    def __init__(self, rows, group, qid, variant):
        self.rows, self.group, self.qid, self.variant = iter(rows), group, qid, variant

    def __call__(self, kind, prompt, body, sample=0):
        return check(next(self.rows), kind, prompt, body, sample, self.group, self.qid, self.variant)

    def done(self):
        assert next(self.rows, None) is None


for group in GROUPS:
    for qid, inp in inputs[group].items():
        folder = OUT / group / qid
        if group == "DSW7":
            raw = check(data(folder / "Q0.json"), "Q0", prompts["Q0"],
                        {"题目原文": inp["question"]}, 0, group, qid, "a")
            conditions = usable_conditions(raw)
            if conditions is None:
                skipped.append(qid)
                continue
            inp["conditions"] = conditions
        for variant in "ab":
            replay = Replay(data(folder / f"calls_{variant}.jsonl", lines=True), group, qid, variant)
            vj = ledger.make_voting_judge(replay, n=3)
            targets = ledger.run_targets(inp, vj, prompts)
            assert json.loads(dump(targets)) == data(folder / f"T_{variant}.json")
            if group == "BCP10":
                _, docs = ledger.load_v16_shared(str(V16 / "results_v16"), qid, variant, gold_docs=True)
            else:
                docs, dcalls = ledger.run_docs(inp, targets, vj, prompts, use_gold=True, gold=gold[group][qid])
                assert json.loads(dump([docs, dcalls])) == data(folder / f"D_{variant}.json")
            chain = ledger.run_chain(inp, targets, docs, vj, prompts, mode="query", gold=gold[group][qid])
            replay.done()
            assert chain == data(folder / f"CHAIN_{variant}.jsonl", lines=True)
            flags[group].update(low_confidence(targets, chain))
            completed[group] += 1
assert files == {p for p in OUT.rglob("*") if p.is_file()}
assert completed == summary["completed"] and skipped == summary["skipped_dsw"]
assert len(files) == 7 + 3*completed["BCP10"] + 4*sum(completed[g] for g in GROUPS if g != "BCP10")
assert counts == summary["counts"] and errors == summary["unjudged_reasons"]
assert flags == summary["no_majority"]
assert counts["DSW7"]["Q0"]["logical"] == 7 and not counts["BCP10"]["DG"]
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v163", "COMPLETED"] and slurm[4] == "0:0"
attempts = sum(c.get("calls", 0) for by_kind in counts.values() for c in by_kind.values())
verified = dict(files=len(files), passes=sum(completed.values()), exact_attempts=attempts, completed=completed,
                no_majority=flags, exact_frozen_replay=True, gold_only_dg=True, v16_bcp_dg_reused=True)
save(ROOT / "VERIFIED.json", verified)
lines = [
    "# v16.3 投票采集", "",
    f"完成 {sum(completed.values())} 遍。Slurm `{slurm[0]}` 退出码 0。"
    f"采集和导出用时 {summary['request_seconds']:.2f} 秒，共 {attempts:,} 次实际请求。",
    "",
    "表内每格依次为调用 / 未判 / 截断，调用包含截断重试。",
    "",
    "| 组 | Q0 | T | DG | Q | V | 无过半 T | 无过半 Q |",
    "|---|---:|---:|---:|---:|---:|---:|---:|",
]
for group in GROUPS:
    triple = [" / ".join(str(counts[group][kind].get(k, 0)) for k in ("calls", "unjudged", "truncated"))
              for kind in KINDS]
    lines.append("| " + " | ".join((group, *triple, str(flags[group]["T"]), str(flags[group]["Q"]))) + " |")
lines += [
    "", "无过半分别读取 T 的 `_low_conf` 和 Q 的 `_low_conf_bet`。统计单位是合并后的一次调用。",
    "原始回执按 sample 保存。已独立回放所有采样、提示词和冻结驱动的输出。",
    "",
    "调度先完成 BCP10 和 SAGE7，再运行 DSW7 和 V31。BCP10 的 DG 来自 v16 对应遍，"
    "DSW7 的 Q0 每条共用。显式参考答案只出现在 DG。",
]
if skipped:
    lines.extend(["", "DSW7 跳过 " + "、".join(skipped)])
for group, entries in errors.items():
    for reason, count in sorted(entries.items()):
        lines.append(f"- {group} `{reason}` {count} 次")
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(verified))
