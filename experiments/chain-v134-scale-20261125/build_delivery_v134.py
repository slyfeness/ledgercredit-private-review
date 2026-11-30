"""Assemble audited v13.4 outputs and exact v13.3/v13.1 comparisons."""
from collections import Counter
from pathlib import Path
from shutil import copyfile
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chain-v133-scale-20261125"))
from build_delivery_v133 import OLD, HOLDOUT, PHASES, digest, group_stats, measure, new_metrics, pct, read, results, verified_tree


def main(root):
    baseline = root.parent / "chain-v131-scale-20261125"
    v133 = root.parent / "chain-v133-scale-20261125"
    run = read(root / "RUN_RECEIPT.json")
    src = root / "results_v134"
    hashes = verified_tree(src, root / "VERIFIED.json")
    verified_tree(v133 / "results_v133", v133 / "VERIFIED.json")
    verified_tree(baseline / "results", baseline / "VERIFIED.json")
    new = tuple(row["query_id"] for row in read(baseline / "SELECTION_v13.json")["selected"])
    ids = OLD + HOLDOUT + new
    assert len(ids) == len(set(ids)) == run["pairs"] == 44
    versions = {"v13.4": src, "v13.3": v133 / "results_v133", "v13.1": baseline / "results"}
    scored = {v: results(p, ids) for v, p in versions.items()}
    all_rows = scored["v13.4"][2]
    stats = measure(all_rows)
    total = Counter()
    for counts in stats.values():
        total.update(counts)
    assert len(all_rows) == run["stages"] and total["requests"] == run["model_requests"] and run["q0_requests"] == 0
    assert all(stats[p]["logical"] == len(all_rows) for p in PHASES[:3])
    report = ["# v13.4 双遍运行记录", "",
        "| 调用 | 通过 | 重试 | 未判 | 截断 | 重试后仍截断 | 平均输入 token | 平均输出 token |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, r in [("Q0（复用）", Counter()), *stats.items(), ("合计", total)]:
        means = [f"{r[k]/r['usage']:,.1f}" if r["usage"] else "—" for k in ("input", "output")]
        report.append(f"| {label} | {r['passed']}/{r['logical']} | {r['retries']} | {r['unjudged']} | {r['truncated']} "
                      f"| {r['still_truncated']} | {means[0]} | {means[1]} |")
    cache = run["prefix_cache"]
    report.extend(["", f"前缀缓存 token 命中率 **{pct(cache['hit_rate'])}**（{cache['hits']:,}/{cache['queries']:,}）。", "",
        "| 分组 | 版本 | 档位一致 | 答案一致 | 低置信步数与占比 |",
        "|---|---|---:|---:|---:|"])
    cohorts = {}
    for label, cohort in (("旧 6 条", OLD), ("留出 8 条", HOLDOUT), ("新 30 条", new)):
        cohorts[label] = {}
        for v, (per_trace, _, _) in scored.items():
            r = group_stats(per_trace, cohort)
            cohorts[label][v] = r
            report.append(f"| {label} | {v} | {r['tier']}/{r['steps']} | {r['answer']}/{r['steps']} "
                          f"| {r['low']}/{r['steps']}（{pct(r['low']/r['steps'])}） |")
    metrics = {}
    for v, (_, a, _) in scored.items():
        selected = [row for q in new for row in a[q]]
        r = new_metrics(selected, False)
        r.pop("dropped_no_key")
        r["broad"] = (sum(ev["broad"] == "是" for row in selected for ev in row["record"]["evidence"])
                      if v == "v13.4" else None)
        metrics[v] = r
    report.extend(["", "| 新 30 条 a 遍 | v13.4 | v13.3 | v13.1 |", "|---|---:|---:|---:|"])
    for label, f in (
        ("平均每步事实数", lambda r: f"{r['facts_per_step']:.2f}（{r['facts']}/{r['steps']}）"),
        ("broad 为是的事实占比", lambda r: "—" if r["broad"] is None else
             f"{pct(r['broad']/r['facts'] if r['facts'] else None)}（{r['broad']}/{r['facts']}）"),
        ("没理会的事实占比", lambda r: f"{pct(r['ignored_share'])}（{r['ignored']}/{r['facts']}）"),
        ("出现「放过线索」的步数", lambda r: str(r["missed"])),
    ):
        report.append(f"| {label} | " + " | ".join(f(x) for x in metrics.values()) + " |")
    votes = [row["q1_votes"] for row in all_rows]
    vote_summary = {"unanimous": sum(v["yes_count"] in (0,3) for v in votes),
                    "split": sum(v["yes_count"] in (1,2) for v in votes),
                    "changed": sum(v["changed_from_primary"] for v in votes)}
    assert vote_summary["unanimous"] + vote_summary["split"] == len(all_rows)
    report.extend(["", f"Q1 投票（{len(votes)} 步）三票一致 {vote_summary['unanimous']} 步，"
        f"2 比 1 有 {vote_summary['split']} 步，多数票相对首票改变 {vote_summary['changed']} 步。", "",
        "| 轨迹 | v13.4 a 遍证据 | v13.3 a 遍证据 | CHAIN | STATE | CONFIDENCE |",
        "|---|---:|---:|---|---|---|"])
    for q in ids:
        tid = f"{q}__rep1"
        def links(folder, ext):
            return " · ".join(f"[{v}](results_v134/{folder}/{tid}/{v}.{ext})" for v in ("a","b"))
        report.append(f"| {tid} | {scored['v13.4'][0][q]['evidence_a']} | {scored['v13.3'][0][q]['evidence_a']} "
                      f"| {links('CHAIN','md')} | {links('STATE','jsonl')} "
                      f"| [核对](results_v134/CONFIDENCE/{tid}/CONFIDENCE.jsonl) |")
    report.extend(["", "[CHAIN](results_v134/CHAIN/) · [STATE](results_v134/STATE/) · [CONFIDENCE](results_v134/CONFIDENCE/)", ""])
    delivery = root / "delivery"
    for path, expected in hashes.items():
        dest = delivery / "results_v134" / path
        dest.parent.mkdir(exist_ok=True, parents=True)
        copyfile(src / path, dest)
        assert digest(dest) == expected
    (delivery / "REPORT.md").write_text("\n".join(report), encoding="utf-8", newline="\n")
    tree = {p.relative_to(delivery).as_posix(): digest(p) for p in delivery.rglob("*") if p.is_file()}
    assert len(tree) == 221
    (root / "DELIVERY_SHA256.json").write_text(json.dumps(tree) + "\n", encoding="utf-8")
    summary = {"run": run, "stats": stats, "overall": total, "cohorts": cohorts,
               "new_a": metrics, "votes": vote_summary}
    (root / "DELIVERY_RECEIPT.json").write_text(json.dumps(summary, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=True))


if __name__ == "__main__":
    main(Path.cwd())

