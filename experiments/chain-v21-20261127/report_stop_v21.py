"""Verify and summarize a stopped run using only the existing partial artifacts."""
from collections import Counter
from pathlib import Path
import json

from stability_v201 import core_ledger

ROOT = Path(__file__).resolve().parent
GROUPS = {"BCP10": (20, 212), "SAGE7": (14, 118), "DSW7": (14, 148), "V31": (52, 648)}
AUDIT_D = {
    "cross_role_support_demoted": "D 跨角色支持降级",
    "cross_role_negation_demoted": "D 跨角色否定降级",
    "missing_requires": "D 否定缺少 requires",
    "invalid_conflict_span": "D 冲突引文未通过核验",
    "q_skipped_empty_step": "空步跳过 Q",
}
AUDIT_Q = {
    "bad_locator": "Q 无效定位",
    "bad_evidence_id": "Q 删除无效证据号",
    "missing_demoted": "Q 待验证降为只是提到",
    "basis_demoted": "Q 文档依据降为记忆或猜测",
    "bad_conflict": "Q 无效冲突",
    "bad_assumption_term": "Q 无效前提词",
    "bad_discussed": "Q 无效讨论项",
    "linked_bet_blocked": "Q 关联角色押注拦截",
    "nonanswer_bet_blocked": "Q 非答案角色押注拦截",
    "v_rolled_back": "V 假排除回滚",
    "v_invalid": "V 无效判决",
    "premise_question_filtered": "前提因在题干中被过滤",
    "premise_supported_filtered": "前提因已有文档支持被过滤",
    "premise_duplicate_filtered": "重复前提被过滤",
}


def get(name):
    return json.loads((ROOT / name).read_bytes())


def read_rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def table(columns, rows):
    return ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns),
            *["| " + " | ".join(map(str, row)) + " |" for row in rows], ""]


progress = get("PROGRESS.json")
stop = get("STOP_AUDIT.json")
raw_checks = get("STOP_OUTPUT_AUDIT.json")
restored = get("HANDOFF_DONE.json")
assert restored["workload_exit"] == 1 and not restored["replay_sealed"]
assert restored["recovered_replicas"] == get("RESTORE_SMOKE.json")["passed"] == 4
assert restored["original_ports_reused"]
assert get("SMOKE.json")["passed"] == 5 and get("SERVICE.json")["context"] == 32768

groups = {}
for group, (expected_chains, expected_steps) in GROUPS.items():
    base = ROOT / "unscored" / group
    audit = Counter()
    passes = Counter()
    eq = compared = steps = pairs = 0
    for case in sorted(base.iterdir()):
        runs = {path.stem: read_rows(path) for path in case.glob("*.jsonl")}
        assert runs.keys() <= {"a", "b"}
        passes.update(runs.keys())
        for rows in runs.values():
            steps += len(rows)
            for row in rows:
                assert "mechanisms" not in row
                for key, label in AUDIT_D.items():
                    audit[label] += row["audit"].get(key, 0)
                for key, label in AUDIT_Q.items():
                    audit[label] += row["q_verified"]["audit"][key]
        if runs.keys() == {"a", "b"}:
            pairs += 1
            for left, right in zip(runs["a"], runs["b"], strict=True):
                assert left["step"] == right["step"]
                compared += 1
                eq += core_ledger(left["ledger_after"]) == core_ledger(right["ledger_after"])
    assert sum(passes.values()) == stop["complete"][group]
    assert steps == stop["steps"][group]
    groups[group] = dict(passes=dict(passes), expected_chains=expected_chains, expected_steps=expected_steps,
                         steps=steps, pairs=pairs, core_ledger=[eq, compared], audit=dict(audit))

counts = {"R0": progress["counts"]["R0"], **stop["counts"]}
report = [
    "# LedgerCredit v21 工程停机报告", "",
    "50 条轨迹的双遍建链在 T 请求截断时终止。两份失败响应均返回 HTTP 200，"
    "生成达到 2,048 token 上限后以 length 结束，JSON 字符串未闭合。两份原始回执均无思考字段和 think 标签，"
    "输入分别是 2,119 和 1,868 token，属于输出截断。", "",
    "停机前有 53/100 遍建链落盘，共 825/1,126 步。Judge 开始后约 16 分 53 秒触发停机。"
    "集群已完成原端口 gpt-oss-120b 四副本恢复，4/4 可应答。", "",
    "执行前校验了指令包 9 项哈希与 v31fix 输入 SHA-256。6 份提示词原样使用。"
    "本机和集群 17 项单测全部通过，32K Qwen 启动冒烟 5/5。", "",
    "## 截断回执", "",
    *table(("轨迹", "遍", "步", "输入 token", "输出 token", "请求秒数"),
           [(342, mode, step, row["usage"]["prompt_tokens"], row["usage"]["completion_tokens"], f"{row['elapsed']:.2f}")
            for mode, step, row in zip(("a", "b"), (7, 6), raw_checks[1:], strict=True)]),
    "## Judge 请求", "",
    *table(("类型", "请求", "未判", "截断", "JSON 重试", "复用回执"),
           [(kind, *(value.get(key, 0) for key in ("calls", "unjudged", "truncated", "json_retries", "reused")))
            for kind, value in counts.items()]),
    "## 已落盘子集的核心账本跨遍一致率", "",
    "下表只比较 a、b 都完整落盘的轨迹。调度优先处理长轨迹，因此这组数字只描述已完成子集。", "",
    *table(("组", "落盘遍数 / 目标", "落盘步数 / 目标", "完整双遍轨迹", "核心账本一致步数 / 比较步数", "一致率"),
           [(group, f"{sum(v['passes'].values())}/{v['expected_chains']}", f"{v['steps']}/{v['expected_steps']}",
             v["pairs"], f"{v['core_ledger'][0]}/{v['core_ledger'][1]}", f"{v['core_ledger'][0]/v['core_ledger'][1]:.1%}")
            for group, v in groups.items()]),
    "## 已落盘子集的程序核验计数", "",
    *table(("核验项", "合计", *GROUPS),
           [(label, sum(v["audit"][label] for v in groups.values()), *(groups[g]["audit"][label] for g in GROUPS))
            for label in (*AUDIT_D.values(), *AUDIT_Q.values())]),
    "## 待完成的验收", "",
    "根据先建全链、再跑 G、最后写机制的规则，本轮停在建链阶段。"
    "G、正式机制计数、全量离线复放和固定尺评分均待完整建链后执行。"
    "这份报告与已落盘轨迹和失败回执存于本地。", "",
    (ROOT / "RULE_DECISIONS.md").read_text(encoding="utf8").rstrip(), "",
]
(ROOT / "REPORT_STOP.md").write_text("\n".join(report), encoding="utf8", newline="\n")
(ROOT / "STOP_METRICS.json").write_text(json.dumps(groups, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
