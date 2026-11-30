"""Summarize the controlled Q1-only comparison from verified receipts."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_bytes())


s = read("SUMMARY.internal.json")
v = read("VERIFIED.json")
preflight = read("PREFLIGHT.json")
assert v["derived_chain_and_statistics_recomputed"] and preflight["baseline_metrics"] == s["metrics"]["v134"]
job = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert job[1:3] == ["ledger-v137-q1", "COMPLETED"] and job[4] == "0:0"
old, new = (s["metrics"][key] for key in ("v134", "v137"))
total = sum(count["requests"] for count in s["call_counts"].values())
assert total == v["exact_attempt_payloads"]
lines = [
    "# v13.7 Q1 查询词对照", "",
    "## 1. 调用", "",
    f"Slurm `{job[0]}` 正常退出。共 {s['logical_votes']:,} 票、{total:,} 次请求，"
    f"调用墙钟 {s['request_seconds']:.1f} 秒。现有四副本服务总并发 {s['workers']}。",
    "", "| 遍 | 逻辑投票 | 实际请求 | 截断 | 未判票 |",
    "|---|---:|---:|---:|---:|",
]
for variant in ("a", "b"):
    row = s["call_counts"][variant]
    lines.append(f"| {variant} | {row['votes']} | {row['requests']} | {row['truncated']} | {row['unjudged']} |")
lines += [
    "", "## 2. Q1 稳定性", "",
    "| 指标 | v13.4 | v13.7 |", "|---|---:|---:|",
    f"| 两遍 targets 完全相同 | {old['targets_equal']}/519 | {new['targets_equal']}/519 |",
    f"| 两遍是否有限定一致 | {old['restriction_equal']}/519 | {new['restriction_equal']}/519 |",
    "",
    "targets 按合并后完整列表逐项比对，包含对象、条件、限定文字及顺序。是否有限定取三票合并后的布尔值。",
    "", "## 3. Q1 输出形态", "",
    "| 指标 | v13.4 a | v13.4 b | v13.7 a | v13.7 b |",
    "|---|---:|---:|---:|---:|",
]
shape = [phase["shape"][variant] for phase in (old, new) for variant in ("a", "b")]
for field, label in (("conditions", "平均每步条件数"), ("all_conditions", "写了全部条件的步数"),
                     ("asks_a", "写了 A 的步数"), ("named", "有非未知对象的步数")):
    values = [f"{row[field] / row['stages']:.3f}" if field == "conditions" else str(row[field]) for row in shape]
    lines.append(f"| {label} | " + " | ".join(values) + " |")
lines += [
    "", "同一步的条件编号合并去重。全部条件包括 A。",
    "", "## 4. 机制", "",
    f"两遍档位一致 **{old['tier_equal']}/519 → {new['tier_equal']}/519**。",
    "", "| 机制 | a 遍 v13.4 | a 遍 v13.7 | 同单元两遍同标 v13.4 | 同单元两遍同标 v13.7 |",
    "|---|---:|---:|---:|---:|",
]
for label in ("自加限定", "原地打转", "重复核实"):
    lines.append(f"| {label} | {old['mechanism_a'].get(label, 0)} | {new['mechanism_a'].get(label, 0)} | — | — |")
for label in ("知错不改", "坚持无据候选", "沿限定走"):
    lines.append(f"| {label} | {old['route_a'].get(label, 0)} | {new['route_a'].get(label, 0)} | "
                 f"{old['route_both'].get(label, 0)} | {new['route_both'].get(label, 0)} |")
lines += [
    "", "## 5. 信用", "",
    "| 版本 | C | R | K | F | 门控后错误路线 | 门控丢弃（按类） |",
    "|---|---:|---:|---:|---:|---:|---|",
]
for version, row in (("v13.4", old), ("v13.7", new)):
    count = row["roles"]
    denom = sum(count.get(key, 0) for key in "CRK")
    assert denom == 519
    share = " | ".join(f"{count.get(role, 0)} ({count.get(role, 0)/denom:.1%})" for role in "CRK")
    drops = ", ".join(f"{key} {value}" for key, value in sorted(row["gate_drops"].items())) or "0"
    lines.append(f"| {version} | {share} | {count.get('F', 0)} | {row['gated_route']} | {drops} |")
lines += [
    "", "每条轨迹 A0 为 ±1。C、R、K 的占比分母为 519 个工具单元，保护单元 F 单列。",
    "", "## 6. 发现的问题", "",
    "- 两遍限定过滤共用同一步旧录制的已知对象名单并集。该名单只供程序过滤。",
    "- 格式重试保留 v13.4 的校验和次数。每次重试仍发送原来的三项用户输入，校验错误只留在回执。",
    "- Q2、Q4、Q5 复用旧录制，可能保留原 Q1 带来的影响。本轮衡量固定其他输出后替换 Q1 的变化。",
]
(ROOT / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"reported": "REPORT.md", "attempts": total, "paired_steps": 519}))
