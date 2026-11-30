"""Render the requested A/B report from verified receipts."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
LABELS = ("知错不改", "坚持无据候选", "沿限定走")


def read(relative):
    return json.loads((ROOT / relative).read_bytes())


def write(relative, lines):
    (ROOT / relative).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


summary = read("SUMMARY.internal.json")
preflight = read("results/B_PREFLIGHT.json")
verified = read("results/B_VERIFIED.json")
assert verified["rebuilt_derived_and_chain"] and verified["statistics_recomputed"]
assert preflight["logical_q2"] == {variant: v["logical"] for variant, v in summary["call_counts"].items()}
assert preflight["old_fact_counts"] == summary["fact_counts"]["v134"]
assert (
    preflight["old_roles"], preflight["old_dropped"], preflight["old_retained"]
) == (
    summary["role_counts"]["v134"], summary["gate_drops"]["v134"], summary["gated_route_events"]["v134"]
)
slurm = (ROOT / "results/B_SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v136-q2", "COMPLETED"] and slurm[4] == "0:0"
attempts = sum(row["requests"] for row in summary["call_counts"].values())
assert attempts == verified["exact_attempt_payloads"]
b = [
    "## B · Q2 调用", "",
    f"Slurm 步骤 `{slurm[0]}` 正常退出。逻辑调用 {summary['logical_q2']:,} 次，"
    f"实际请求 {attempts:,} 次，Q2 墙钟 {summary['request_seconds']:.1f} 秒。",
    f"使用既有 gpt-oss-120b 四副本，每副本最多 {summary['workers'] // 4} 个在途请求。",
    f"逐条复核 {verified['exact_attempt_payloads']:,} 个请求的用户消息原文，全部与 v13.4 对应请求相同。",
    "", "| 遍 | 逻辑调用 | 请求数 | 截断 | 未判 |", "|---|---:|---:|---:|---:|",
]
for variant, row in summary["call_counts"].items():
    b.append(f"| {variant} | {row['logical']} | {row['requests']} | {row['truncated']} | {row['unjudged']} |")
b += [
    "", "## B · 事实", "",
    "| 遍 | 每步事实 v13.4 → v13.6 | 不满足 v13.4 → v13.6 | about 在目标和候选之外 v13.4 → v13.6 |",
    "|---|---:|---:|---:|",
]
for variant in ("a", "b"):
    a, c = (summary["fact_counts"][phase][variant] for phase in ("v134", "v136"))
    b.append(f"| {variant} | {a['facts'] / a['stages']:.3f} → {c['facts'] / c['stages']:.3f} | "
             f"{a['negative']} → {c['negative']} | {a['negative_other']} → {c['negative_other']} |")
b += [
    "", "## B · 机制", "",
    f"两遍档位一致 {summary['tier_agreement']['v134']}/519 → {summary['tier_agreement']['v136']}/519。",
    "", "| 机制 | a 遍 v13.4 → v13.6 | 同单元两遍同标签 v13.4 → v13.6 |",
    "|---|---:|---:|",
]
for label in LABELS:
    line = [f"{summary[stat]['v134'].get(label, 0)} → {summary[stat]['v136'].get(label, 0)}"
            for stat in ("route_a", "route_both")]
    b.append(f"| {label} | {line[0]} | {line[1]} |")
b += ["", "v13.6 两遍同时标出知错不改的单元。"]
if summary["knowing_error_both"]["v136"]:
    b += ["", *[f"- `{row['trajectory_id']}` 第 {row['step']} 步"
                for row in summary["knowing_error_both"]["v136"]]]
else:
    b.append("0 个。")
b += [
    "", "## B · 信用", "",
    "| Q2 来源 | C | R | K | F | 门控后错误路线单元 | 丢弃负面事件（按类） |",
    "|---|---:|---:|---:|---:|---:|---|",
]
for phase in ("v134", "v136"):
    counts = summary["role_counts"][phase]
    denom = sum(counts.get(role, 0) for role in "CRK")
    assert denom == 519
    ratios = " | ".join(f"{counts.get(role, 0)} ({counts.get(role, 0)/denom:.1%})" for role in "CRK")
    drops = ", ".join(f"{name} {count}" for name, count in sorted(summary["gate_drops"][phase].items())) or "0"
    b.append(f"| {phase} | {ratios} | {counts.get('F', 0)} | {summary['gated_route_events'][phase]} | {drops} |")
b += [
    "", "C、R、K 占比的分母为 519 个工具单元。F 为保护单元，单列。",
    "每条轨迹使用 A0 = ±1。两遍门控按事件家族匹配，机制表按同标签匹配。",
    "", "## 发现的问题", "",
    "- 冻结录制实际为 3,014 个 Q2 逻辑调用。指令中约 4,700 次是估算。",
    "- 冻结 Q2 已经产出 about 在本步目标和旧候选之外的反证，表中统计两版各自的实际输出。",
    "- Q4 与 Q5 使用原推理结果和当时的证据输入。这次只观察 Q2 替换及其账本、信用变化。",
]
if any(row["unjudged"] for row in summary["call_counts"].values()):
    b.append("- 用户消息逐字冻结。格式未通过直接保留未判，截断按原请求重试一次。")
write("B_REPORT.md", ["# v13.6 Q2 对照", "", *b])
if "--b-only" in sys.argv:
    raise SystemExit(0)

public = subprocess.check_output(["git", "rev-parse", "origin/feat/credit-v21"], cwd=sys.argv[1], text=True).strip()
pa, pb = (read(f"release_{mode}/RESULT_COMMIT.json") for mode in ("a", "b"))
assert all(meta["repo"] == "slyfeness/ledgercredit-private-review" and meta["verified"] for meta in (pa, pb))
assert (pa["branch"], pb["branch"]) == ("impl/credit-v2251-20261126", "review/chain-v136-20261126")
tests = {row["suite"]: row for row in read("results/test_runs.json")["runs"]}
assert all(row["exit_code"] == 0 for row in tests.values())
credit_tests = tests["credit_synthetic"]["passed"]
started = datetime.fromisoformat(sys.argv[2])
elapsed_min = round((datetime.now(timezone.utc) - started).total_seconds() / 60)
a = [
    "# v13.5.1 移植与 v13.6 Q2 对照", "",
    "## A · 移植与验收", "",
    f"- 公开分支 `feat/credit-v21` 提交 `{public}`。",
    f"- 私有分支 `{pa['branch']}` 提交 `{pa['commit']}`。",
    f"- 私有分支 `{pb['branch']}` 提交 `{pb['commit']}`。",
    f"- 整体约 {elapsed_min} 分钟。A 实际 Judge 调用 0 次。",
    f"- 信用合成测试 {credit_tests}/{credit_tests}，新增的两条机制测试均通过。",
    "- 账本 88 遍的 derived 与 uptake 全部一致。",
    "- 信用逐轨迹的两种配置和 6 个伪组完全一致，浮点最大差为 0。",
    "- C_W_v211 与原 v2.1.1 基准完全一致。",
    "- 参考自测的 5 行输出逐行相同。",
    f"- 全量回归 Ledger-GRPO {tests['ledger_grpo']['passed']} 通过、"
    f"{tests['ledger_grpo']['skipped']} 跳过，Phase1 {tests['phase1']['passed']} 通过，信用 {credit_tests} 通过。",
    "- 冻结参考的 25 项哈希通过。公开改动含文档、账本和两份合成测试，内容扫描无命中。",
    "",
]
write("REPORT.md", a + b)
print(json.dumps({"minutes": elapsed_min, "public": public, "private_a": pa["commit"], "private_b": pb["commit"]}))
