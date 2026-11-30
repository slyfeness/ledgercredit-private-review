"""Verify the private delivery and summarize the paired v12.3 run."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

from ledger_v123 import same
from v122_inputs import HOLD, OLD, IDS, HASHES

root = Path(__file__).resolve().parent
v122 = root.parent / "chain-v122-all14-20261125"


def read(path):
    return json.loads(path.read_bytes())


def state(folder, qid, variant):
    path = folder / "STATE" / f"{qid}__rep1" / f"{variant}.jsonl"
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def checked_tree(path, expected):
    assert {p.relative_to(path).as_posix(): digest(p)
            for p in path.rglob("*") if p.is_file()} == expected


def calls(rows):
    for row in rows:
        for phase, items in row["calls"].items():
            for call in items if phase in ("Q2", "Q5") else [items]:
                yield phase, call


def by_phase(rows):
    stats = {f"Q{i}": defaultdict(int) for i in range(1, 6)}
    for phase, call in calls(rows):
        tally = stats[phase]
        tally["calls"] += 1
        tally["passed"] += bool(call["passed"])
        tally["unjudged"] += not call["passed"]
        attempts = call["attempts"]
        tally["retries"] += len(attempts) - 1
        for attempt in attempts:
            r = attempt["receipt"]
            tally["requests"] += 1
            tally["truncated"] += r.get("finish_reason") == "length"
            stray = attempt.get("q3_stray_keys", [])
            tally["stray_keys"] += len(stray)
            tally["attempts_with_stray"] += bool(stray)
            try:
                usage = json.loads(r["raw_response"])["usage"]
                ns = usage["prompt_tokens"], usage["completion_tokens"]
            except (TypeError, ValueError, KeyError):
                continue
            if all(type(n) is int and n >= 0 for n in ns):
                tally["usage"] += 1
                tally["input"] += ns[0]
                tally["output"] += ns[1]
        tally["calls_with_stray"] += bool(call.get("q3_stray_keys"))
    return stats


def mean(tokens, n):
    return f"{tokens/n:,.1f}" if n else "—"


def evidence(rows):
    return sum(len(r["record"]["evidence"]) for r in rows)


source = root / "results"
baseline = v122 / "results"
verified = read(root / "VERIFIED.json")
run = read(root / "RUN_RECEIPT.json")
checked_tree(source, verified["files"])
checked_tree(baseline, read(v122 / "VERIFIED.json")["files"])
assert len(verified["files"]) == 56 and run["runs"] == 28 and run["stages"] == 308
all_rows, agreement = [], {}
for qid in IDS:
    a, b = (state(source, qid, variant) for variant in ("a", "b"))
    assert a and [r["step"] for r in a] == [r["step"] for r in b] == list(range(1, len(a)+1))
    da, db = ([r["derived"] for r in variant] for variant in (a, b))
    xa, xb = ([r["chain"]["answer"] for r in variant] for variant in (da, db))
    agreement[qid] = {
        "steps": len(a),
        "tier": sum(x["tier"] == y["tier"] for x, y in zip(da, db, strict=True)),
        "answer": sum((x is None and y is None) or same(x, y)
                      for x, y in zip(xa, xb, strict=True)),
        "evidence_a": evidence(a),
        "baseline_evidence_a": evidence(state(baseline, qid, "a")),
        "missed_gold": [{"step":r["step"],"sources": sorted({
            "排除" if key.startswith("排除:") else "返回原文" if key.startswith("返回:") else "证据"
            for key in r["missed_gold"]
        })} for r in da if r["missed_gold"]],
    }
    all_rows += a + b

assert len(all_rows) == 308
stats = by_phase(all_rows)
total = defaultdict(int)
for tally in stats.values():
    for key, value in tally.items():
        total[key] += value
assert total["requests"] == run["model_requests"] == verified["requests"]
assert total["stray_keys"] == verified["stray_keys"]
stats["合计"] = total
assert stats["Q2"]["calls"] == verified["q2_calls"]
cache = run["prefix_cache"]

report = [
    "# v12.3 合并运行记录", "",
    "| 调用 | 通过 | 重试 | 未判 | 截断 | 含多余键的调用 | 含多余键的尝试 | 多余键项数 | 平均输入 token | 平均输出 token | 用量回执 |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for phase, t in stats.items():
    columns = [phase, f'{t["passed"]}/{t["calls"]}', t["retries"], t["unjudged"], t["truncated"],
               t["calls_with_stray"], t["attempts_with_stray"], t["stray_keys"],
               mean(t["input"], t["usage"]), mean(t["output"], t["usage"]),
               f'{t["usage"]}/{t["requests"]}']
    report.append("| " + " | ".join(map(str, columns)) + " |")

report += [
    "",
    "均值按所有有用量回执的请求计算，包含重试。多余键项数按实际尝试累计。",
    "",
    f"前缀缓存 token 命中率 {cache['hit_rate']:.2%}（{cache['hits']:,} / {cache['queries']:,}）。",
    "",
    "Q2 的统计单位为单篇新文档。",
    "",
    "| 分组 | 步数 | 档位一致 | 答案一致 |",
    "|---|---:|---:|---:|",
]
groups = {}
for label, cohort in (("旧 6 条", OLD), ("留出 8 条", HOLD)):
    g = {k:sum(agreement[q][k] for q in cohort) for k in ("steps", "tier", "answer")}
    groups[label] = g
    report.append(f"| {label} | {g['steps']} | {g['tier']}/{g['steps']} | {g['answer']}/{g['steps']} |")
report += [
    "", "两个答案都为空记为一致，有名字时按 ledger 的 same() 比较。", "",
    "| 轨迹 | v12.3 a 遍证据 | v12.2 a 遍证据 | 放过正确线索（a 遍） | CHAIN | STATE |",
    "|---|---:|---:|---|---|---|",
]
for qid, e in agreement.items():
    tid = qid + "__rep1"
    misses = "、".join(f"第 {m['step']} 步（{' / '.join(m['sources'])}）" for m in e["missed_gold"]) or "—"
    chain = " · ".join(f"[{i}](results_v123/CHAIN/{tid}/{i}.md)" for i in ("a", "b"))
    saved = " · ".join(f"[{i}](results_v123/STATE/{tid}/{i}.jsonl)" for i in ("a", "b"))
    report.append(f"| {tid} | {e['evidence_a']} | {e['baseline_evidence_a']} | {misses} | {chain} | {saved} |")
report += ["",
           "[STATE 目录](results_v123/STATE/) · [旧 6 条条件](CONDITIONS_v10.json) · "
           "[留出条件](CONDITIONS_holdout.json) · [所问对象类型](ANSWER_TYPES_all14.json)", ""]

delivery = root / "delivery"
for name, sha in verified["files"].items():
    target = delivery / "results_v123" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    copyfile(source / name, target)
    assert digest(target) == sha
for name in ("CONDITIONS_v10.json", "CONDITIONS_holdout.json", "ANSWER_TYPES_all14.json"):
    p = root / name if name=="ANSWER_TYPES_all14.json" else v122 / "input" / name
    copyfile(p, delivery / name)
    assert HASHES[name] == digest(delivery / name)
(delivery / "REPORT.md").write_bytes("\n".join(report).encode("utf-8"))
assert sum(p.is_file() for p in delivery.rglob("*")) == 60
receipt = {"run":run, "stats":stats, "cohorts":groups, "by_trajectory":agreement}
(root / "DELIVERY_RECEIPT.json").write_bytes((json.dumps(receipt, ensure_ascii=False)+"\n").encode("utf-8"))
print(json.dumps({"calls":total["requests"],"unjudged":total["unjudged"],
                  "stray_keys":total["stray_keys"],"cohorts":groups},ensure_ascii=True))
