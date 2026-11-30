"""Write the requested compact v14 experimental report."""
from pathlib import Path

from ledger_v14 import NEG, POS, TURN_TYPES
from v14_runner import PHASES, read


ROOT = Path(__file__).resolve().parent
summary = read(ROOT / "SUMMARY.internal.json")
verified = read(ROOT / "VERIFIED.json")
preflight = read(ROOT / "PREFLIGHT.json")
assert verified["metrics_rebuilt"] and verified["exact_paired_qp_qt_qm"]
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-v14", "COMPLETED"] and slurm[4] == "0:0"
stats = summary["per_pass"]
calls = [stats[v]["calls"][p] for v in "ab" for p in PHASES]
used = sum(c.get("requests", 0) for c in calls)
assert used == verified["exact_wire_requests"]
lines = [
    "# v14 意图与转折实验", "", "## 1. 调用", "",
    f"44 条训练轨迹各跑两遍，519 个配对步。Slurm `{slurm[0]}` 正常退出。"
    f"请求阶段墙钟 {summary['request_seconds']:.2f} 秒，共 {used:,} 次请求，四副本合计最大并发 32。",
    "", "| 问题 | a 遍调用 / 截断 / 未判 | b 遍调用 / 截断 / 未判 | 平均请求耗时（秒） |",
    "|---|---:|---:|---:|",
]
for phase in PHASES:
    values = [" / ".join(str(stats[v]["calls"][phase].get(key, 0))
                         for key in ("requests", "truncated", "unjudged")) for v in "ab"]
    elapsed = verified["mean_request_seconds"][phase]
    lines.append(f"| {phase} | {values[0]} | {values[1]} | " + (f"{elapsed:.2f}" if elapsed is not None else "—") + " |")
diff = summary["different_inputs"]
lines += [
    "",
    "QP、QT、QM 两遍的请求输入逐步比较完全一致。"
    f"Q5 在 {diff['Q5']}/519 步的请求列表不同，"
    f"其中 {verified.get('q5_trigger_count_differs', 0)} 步触发次数不同，"
    f"{verified.get('q5_only_one_pass_triggered', 0)} 步只在一遍触发。",
    "未判原因 " + ("、".join(f"`{key}` {n} 次" for key, n in sorted(verified["unjudged_reasons"].items()))
                   if verified["unjudged_reasons"] else "无") + "。",
    "",
    "两遍统一使用 a 遍的 Q2 证据，账本也使用这份证据。"
    f"原 Q2 证据不同的 {preflight['paired_policy_preflight']['evidence_diff']} 步不计入本轮稳定性差异，"
    "正式流程由按（题目，文档）缓存解决。本轮比较固定证据后 v14 三问自身的稳定性，"
    "下游机制还受各自冻结的 v13.7 Q1 结果及条件触发的 Q5 影响。",
    "", "## 2. 程序核对", "", "| 原因 | a 遍 | b 遍 |", "|---|---:|---:|",
]
drop_labels = {
    "quote not found": "引用的原话找不到",
    "object not named in the thinking": "对象没点名",
    "unknown condition": "条件不认识",
    "question phrase not found": "题目原话找不到",
    "ineligible fact": "QM 事实不合格",
    "unknown turn fact reference cleared": "QT 事实编号无效（清空引用，保留转折）",
    "unknown type": "转折类型不认识",
}
assert set().union(*(stats[v]["drops"] for v in "ab")) <= set(drop_labels)
for reason, label in drop_labels.items():
    lines.append(f"| {label} | {stats['a']['drops'].get(reason, 0)} | {stats['b']['drops'].get(reason, 0)} |")
lines += [
    "", "QP 逐票核对，表中计入各票被丢弃的条目。QT 的转折和最押对象分别核对。",
    "", "## 3. 输出形态", "", "| 指标 | a 遍 | b 遍 |", "|---|---:|---:|",
]
shapes = [stats[v]["shape"] for v in "ab"]
lines.append("| 每步平均转折 | " + " | ".join(
    f"{sum(shape.get(t, 0) for t in TURN_TYPES) / shape['stages']:.3f}" for shape in shapes) + " |")
for key, label in ([(t, t) for t in TURN_TYPES] + [("steps_with_premises", "有前提的步数"),
                   ("steps_with_believed", "有最押对象的步数"), ("ignored", "放过线索条数")]):
    lines.append(f"| {label} | {shapes[0].get(key, 0)} | {shapes[1].get(key, 0)} |")
lines += ["", "两遍均有效时，按程序核对后的输出比较："]
for phase, label in (("QP", "有没有前提"), ("QT", "转折列表和最押对象"), ("QM", "放过线索的事实编号集合")):
    lines.append(f"- {phase} {label}一致 {verified.get(phase + '_same', 0)}/{verified.get(phase + '_valid_pairs', 0)} 步。")
mechanisms = summary["mechanisms"]
lines += [
    "", "## 4. 机制", "", "| 机制 | a 遍 | 同一步两遍都标出 | 门控后 |", "|---|---:|---:|---:|",
]
for label in POS + NEG:
    values = [str(mechanisms[k].get(label, 0)) for k in ("a", "both", "gated")]
    lines.append(f"| {label} | " + " | ".join(values) + " |")
lines += [
    "", f"两遍原始机制集合完全相同 {mechanisms['exact']}/519 步。"
    f"两边负面集合都只计共同项后，集合完全相同 {mechanisms['exact_after_negative_gate']}/519 步。"
    "门控输出的正面机制取 a 遍。",
    "", "## 5. 发现的问题", "",
    "- 冻结账本允许引文经过规范化后命中，或至少 80% 的词出现。因此核对通过也可能存在非逐字引用。",
    "- 冻结账本用下一段思考、下次查询、正式答案拼接文本核对转折和对象。仅在查询或答案出现的证据也可能通过。",
    f"- 同一步多个否定指向同一对象共 {verified.get('same_object_multi_q5_steps', 0)} 个步次。"
    "这类步骤逐条保留 Q5 回执，账本按对象取第一条有效 Q5 结果。",
    "- STATE 保留 v13.4 的原调用及旧 derived 供追溯。v14 使用 record 的 targets 和 evidence，以及新增 v14 回执和 derived_v14。",
]
(ROOT / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("REPORT.md")
