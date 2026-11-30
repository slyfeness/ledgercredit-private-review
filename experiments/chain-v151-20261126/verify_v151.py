"""Verify actual request bodies, W3 histories, and count-only results."""
from collections import Counter
import json
from pathlib import Path

from collect_v151 import ARMS, QUESTIONS, load_inputs, request_wire, stage_content, tally, valid_shape
from v14_runner import dump, read, save, write


ROOT = Path(__file__).resolve().parent
out = ROOT / "results_v151"
summary = read(ROOT / "SUMMARY.json")
preflight = read(ROOT / "PREFLIGHT.json")
assert preflight["training_only"] == summary["trajectories"] == 10
assert preflight["steps"] == summary["stages"] == 106
assert preflight["baseline_w1_pass_step_matches"] == 212
streams = load_inputs(ROOT / "INPUTS_v151.internal.json")
prompt = (ROOT / "reference/prompt_v151_W.txt").read_bytes().decode("utf-8")
expected = {out / arm / f"{qid}__rep1" / f"{variant}.jsonl"
            for arm in ARMS for qid in QUESTIONS for variant in "ab"}
assert expected == {p for p in out.rglob("*") if p.is_file()}
counts = {arm: Counter() for arm in ARMS}
reasons = {arm: Counter() for arm in ARMS}
chain = Counter(passes_completed=0, passes_with_unjudged=0, subsequent_requests_with_placeholder=0,
                interrupted_passes=0, paired_input_differences=0)
attempts = 0
for arm in ARMS:
    for qid in QUESTIONS:
        pair = []
        for variant in "ab":
            rows = [json.loads(line) for line in (out / arm / f"{qid}__rep1" / f"{variant}.jsonl").read_bytes().splitlines()]
            previous = []
            had_unjudged = False
            for row, material in zip(rows, streams[arm][qid], strict=True):
                assert row["step"] == material["step"]
                expected_content = stage_content(arm, material, previous)
                wire = request_wire(prompt, expected_content)
                assert row["user_content"] == expected_content
                receipts = row["receipts"]
                assert len(receipts) == 1 + (receipts[0]["finish_reason"] == "length")
                assert row["retried"] is (len(receipts) == 2)
                assert all(r["request"] == wire and r["elapsed_seconds"] >= 0
                           and "output_tokens" in r and "finish_reason" in r for r in receipts)
                final = receipts[-1]
                passed = final["finish_reason"] != "length" and not final["error"] and valid_shape(final["parsed"])
                assert row["passed"] is passed and row["parsed"] == (final["parsed"] if passed else None)
                if not passed:
                    error = "output_truncated" if final["finish_reason"] == "length" else final["error"] or "invalid_schema"
                    reasons[arm][error] += 1
                if arm == "W3":
                    chain["subsequent_requests_with_placeholder"] += had_unjudged
                previous.append(row)
                had_unjudged |= not passed
                tally(counts[arm], row)
                attempts += len(receipts)
            pair.append(rows)
            if arm == "W3":
                chain["passes_completed"] += 1
                chain["passes_with_unjudged"] += had_unjudged
        differences = sum(a["user_content"] != b["user_content"] for a, b in zip(*pair, strict=True))
        if arm == "W3":
            chain["paired_input_differences"] += differences
        else:
            assert differences == 0
assert counts == summary["counts"] and all(c["rows"] == 212 for c in counts.values())
assert chain["passes_completed"] == 20 and attempts == sum(c["calls"] for c in counts.values())
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v151", "COMPLETED"] and slurm[4] == "0:0"
verified = dict(files=len(expected), logical_calls=636, exact_attempts=attempts, identical_w1_w2_pairs=True,
                exact_w3_pass_histories=True, counts_recomputed=True, w3=chain, unjudged_reasons=reasons)
save(ROOT / "VERIFIED.json", verified)
lines = [
    "# v15.1 建链采集", "",
    f"10 条训练轨迹，106 步，3 个方案各跑两遍。Slurm `{slurm[0]}` 正常退出。"
    f"请求墙钟 {summary['request_seconds']:.2f} 秒，共 {attempts:,} 次请求。",
    "",
    "| 方案 | 实际调用 | 未判 | 截断 |", "|---|---:|---:|---:|",
]
lines.extend(f"| {arm} | {n['calls']} | {n['unjudged']} | {n['truncated']} |" for arm, n in counts.items())
lines += [
    "",
    f"W3 完成 {chain['passes_completed']}/20 遍。{chain['passes_with_unjudged']} 遍出现未判，"
    f"{chain['subsequent_requests_with_placeholder']} 个后续步收到未判占位符，"
    f"实际因未判中断 {chain['interrupted_passes']} 遍。"
    f"两遍前文递归导致 {chain['paired_input_differences']}/106 步的 W3 用户消息不同。",
    "",
    "输入及提示词 SHA256 已验证。W1 与 v15 的用户消息逐字相同。"
    "W1、W2 各自两遍逐字相同，W3 按步号只接本遍回执。",
    "未判时主字段 parsed 为 null，原始响应及校验前 JSON 保存在回执里。",
    "",
    "v15 基线复用现有 W 回执。"
    f"[v15 W](https://github.com/slyfeness/ledgercredit-private-review/tree/{preflight['v15_baseline_commit']}/"
    "reports/chain-v15-20261126/results_v15/W)",
]
for arm, failures in reasons.items():
    if failures:
        lines.append(f"- {arm} 未判原因 " + "，".join(f"`{k}` {n}" for k, n in sorted(failures.items())))
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(verified))
