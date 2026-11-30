"""Verify each request, pass pairing, and reader step reporting."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from collect_v15 import ARMS, IDS, chain_text, reader_body, sources, tally, valid_shape
from v14_runner import dump, make_wire, read, save, write


ROOT = Path(__file__).resolve().parent
out = ROOT / "results_v15"
summary = read(ROOT / "SUMMARY.json")
inputs = read(ROOT / "INPUTS.json")
ideal = ROOT / "reference/IDEAL_CHAIN_LINES.internal.json"
assert sha256(ideal.read_bytes()).hexdigest() == inputs["ideal_source_sha256"]
assert inputs["training_only_count"] == summary["trajectories"] == 10 and summary["stages"] == 106
suffixes = {"W": "jsonl", "R_judge": "json", "R_ideal": "json"}
expected = {out / arm / tid / f"{variant}.{suffixes[arm]}" for arm in ARMS for tid in IDS for variant in "ab"}
assert expected == {p for p in out.rglob("*") if p.is_file()}
original = sources(inputs["v134_a_state_sha256"], ROOT.parent / "chain-v134-scale-20261125/results_v134/STATE",
                   read(ideal)["chains"])
prompts = {kind: (ROOT / "reference" / f"prompt_v15_{kind}.txt").read_bytes().decode("utf-8") for kind in "WR"}
counts = {arm: Counter() for arm in ARMS}
format_issues = {arm: Counter() for arm in ARMS}


def verify_row(arm, row, body, *, stage=None, count=None):
    kind = "W" if arm == "W" else "R"
    wire = make_wire(prompts[kind], body)
    assert row.get("step") == stage and row["user_content"] == wire["messages"][1]["content"]
    receipts = row["receipts"]
    assert len(receipts) == 1 + (receipts[0]["finish_reason"] == "length")
    assert all(r["request"] == wire and r["elapsed_seconds"] >= 0 for r in receipts)
    last = receipts[-1]
    expected_passed = last["finish_reason"] != "length" and not last["error"] and valid_shape(kind, last["parsed"])
    assert row["parsed"] == last["parsed"] and row["passed"] is expected_passed
    if not expected_passed:
        reason = "output_truncated" if last["finish_reason"] == "length" else last["error"] or "invalid_json_shape"
        format_issues[arm][reason] += 1
    tally(counts[arm], row, count)


different_judge_inputs = 0
for tid, item in original.items():
    steps = item["steps"]
    judge_inputs = []
    for variant in "ab":
        rows = [json.loads(line) for line in (out / "W" / tid / f"{variant}.jsonl").read_bytes().splitlines()]
        for number, (row, body) in enumerate(zip(rows, steps, strict=True), 1):
            verify_row("W", row, body, stage=number)
        first, answer = steps[0], steps[-1]["正式答案"]
        generated = reader_body(first, chain_text(rows), answer)
        judge_inputs.append(generated)
        for arm, body in (("R_judge", generated), ("R_ideal", reader_body(first, item["ideal"], answer))):
            verify_row(arm, read(out / arm / tid / f"{variant}.json"), body, count=len(steps))
    different_judge_inputs += judge_inputs[0] != judge_inputs[1]
assert [counts[arm]["rows"] for arm in ARMS] == [212, 20, 20]
assert counts == summary["counts"]
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v15", "COMPLETED"] and slurm[4] == "0:0"
result = dict(files=len(expected), logical_calls=252, exact_attempts=sum(c["calls"] for c in counts.values()),
              exact_w_and_ideal_pairs=True, exact_judge_chain_linkage=True, r_judge_input_diff=different_judge_inputs,
              counts_recomputed=True, format_issues=format_issues)
save(ROOT / "VERIFIED.json", result)
lines = [
    "# v15 建链和读链采集", "",
    f"10 条训练轨迹，106 步，各跑两遍。Slurm `{slurm[0]}` 正常退出。"
    f"运行墙钟 {summary['wall_seconds']:.2f} 秒，"
    f"W 请求阶段 {summary['w_seconds']:.2f} 秒，R 请求阶段 {summary['r_seconds']:.2f} 秒。",
    "",
    "| 方案 | 实际调用 | 未判 | 截断 | 步数不符 | 步号覆盖不符 | 步数不可核对 |",
    "|---|---:|---:|---:|---:|---:|---:|",
]
for arm, c in counts.items():
    stats = [c.get(k, "—") for k in (
        "calls", "unjudged", "truncated", "step_count_mismatch", "step_ids_mismatch", "step_count_unavailable")]
    lines.append("| " + " | ".join(map(str, [arm, *stats])) + " |")
lines += [
    "",
    "通过状态按输出结构校验。步数和步号覆盖单列。"
    "回执保留响应原文、解析结果和请求时间。"
    "三栏中的换行合为空格，保证每步占一行。"
    "正式答案沿用轨迹原文，空提交写为“未交卷”。",
    "",
    f"W 和 R-ideal 两遍的请求逐字一致。R-judge 各遍逐条匹配对应 W，"
    f"因此有 {different_judge_inputs}/10 条轨迹的两遍 R-judge 用户消息不同。",
]
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(result))
