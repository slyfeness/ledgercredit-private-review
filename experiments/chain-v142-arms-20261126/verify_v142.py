"""Verify the complete collection and write only counts and provenance."""
from collections import Counter
import json
from pathlib import Path

from collect_v142 import ARMS, IDS, sources, tally, valid_shape
from v14_runner import dump, make_wire, read, save, write


ROOT = Path(__file__).resolve().parent
output = ROOT / "results_v142"
source = ROOT.parent / "chain-v134-scale-20261125/results_v134/STATE"
summary = read(ROOT / "SUMMARY.json")
manifest = read(ROOT / "INPUTS.json")
assert manifest["training_only_count"] == summary["trajectories"] == 10 and summary["stages"] == 106
expected = {output / arm / tid / f"{v}.jsonl" for arm in ARMS for tid in IDS for v in "ab"}
assert expected == {path for path in output.rglob("*") if path.is_file()}
planned = sources(manifest["v134_a_state_sha256"], source)
counts = {arm: Counter() for arm in ARMS}
format_issues = Counter()
for arm in ARMS:
    prompt = (ROOT / "reference" / f"arm_{arm}.txt").read_bytes().decode("utf-8")
    for tid in IDS:
        pair = [[json.loads(line) for line in (output / arm / tid / f"{v}.jsonl").read_bytes().splitlines()]
                for v in "ab"]
        for number, (a, b, inputs) in enumerate(zip(*pair, planned[tid], strict=True), 1):
            wire = make_wire(prompt, inputs[arm])
            for row in (a, b):
                assert row["step"] == number and row["user_content"] == wire["messages"][1]["content"]
                assert set(row) == {"step", "user_content", "parsed", "passed", "receipts"}
                receipts = row["receipts"]
                assert len(receipts) == 1 + (receipts[0]["finish_reason"] == "length")
                assert all(r["request"] == wire and r["elapsed_seconds"] >= 0 for r in receipts)
                last = receipts[-1]
                passed = last["finish_reason"] != "length" and not last["error"] and valid_shape(arm, last["parsed"])
                assert row["passed"] is passed and row["parsed"] == last["parsed"]
                tally(counts[arm], row)
                if not passed:
                    reason = ("截断" if last["finish_reason"] == "length"
                              else last["error"] or "JSON 字段形状不符")
                    format_issues[reason] += 1
assert all(c["rows"] == 212 for c in counts.values()) and counts == summary["arms"]
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v142", "COMPLETED"] and slurm[4] == "0:0"
requests = sum(c["calls"] for c in counts.values())
verified = dict(files=len(expected), rows=1484, exact_requests=requests, exact_paired_inputs=True,
                totals_recomputed=True, format_issues=dict(format_issues))
save(ROOT / "VERIFIED.json", verified)
lines = [
    "# v14.2 Judge 对照采集", "",
    f"10 条训练轨迹，106 步，每步 7 个方案、各两遍。Slurm `{slurm[0]}` 正常退出。"
    f"请求墙钟 {summary['request_seconds']:.2f} 秒，共 {requests:,} 次请求。",
    "",
    "| 方案 | 实际调用 | 未判 | 截断 |", "|---|---:|---:|---:|",
]
lines.extend(f"| {arm} | {c['calls']} | {c['unjudged']} | {c['truncated']} |" for arm, c in counts.items())
lines.extend([
    "",
    "未判按响应 JSON 的必填字段和类型校验，保留原始回执及已解析的内容。"
    "末步正式答案单独附给 T 系列。两遍用户消息逐字一致，截断重试原请求。",
    "",
    "v14 基线沿用对应轨迹现有 QP、QT 回执。"
    f"[v14 STATE](https://github.com/slyfeness/ledgercredit-private-review/tree/{manifest['v14_baseline_commit']}/"
    f"{manifest['v14_baseline_directory']}/results_v14/STATE)",
])
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(verified))
