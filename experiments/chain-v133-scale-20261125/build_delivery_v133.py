"""Assemble the private v13.3 report from verified artifacts and v13.1."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

from ledger_v133 import same

OLD = ("170","205","853","18","55","1190")
HOLDOUT = ("270","299","319","301","405","183","233","342")
PHASES = ("Q1.1","Q1.2","Q1.3","Q2","Q3","Q4","Q5")


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows_in(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def verified_tree(root, receipt):
    expected = read(receipt)["files"]
    actual = {path.relative_to(root).as_posix(): digest(path)
              for path in root.rglob("*") if path.is_file()}
    assert actual == expected and len(actual) == 220
    return actual


def calls(row):
    for ballot in row["q1_votes"]["ballots"]:
        yield f"Q1.{ballot['number']}", ballot["call"]
    for phase in ("Q2", "Q3", "Q4", "Q5"):
        entries = row["calls"][phase]
        for call in entries if phase in ("Q2", "Q5") else [entries]:
            yield phase, call


def measure(rows):
    totals = {phase: Counter() for phase in PHASES}
    for row in rows:
        for phase, call in calls(row):
            counts = totals[phase]
            counts["logical"] += 1
            counts["passed"] += bool(call["passed"])
            counts["unjudged"] += not call["passed"]
            counts["retries"] += len(call["attempts"]) - 1
            for attempt in call["attempts"]:
                receipt = attempt["receipt"]
                length = receipt["finish_reason"] == "length"
                counts["requests"] += 1
                counts["truncated"] += length
                counts["still_truncated"] += length and attempt["truncation_retry"]
                try:
                    usage = json.loads(receipt["raw_response"])["usage"]
                    inputs, outputs = usage["prompt_tokens"], usage["completion_tokens"]
                except (ValueError, TypeError, KeyError):
                    continue
                if type(inputs) is int and type(outputs) is int:
                    counts["usage"] += 1
                    counts["input"] += inputs
                    counts["output"] += outputs
    return totals


def pct(value):
    return "—" if value is None else f"{value:.2%}"


def evidence(rows):
    return sum(len(row["record"]["evidence"]) for row in rows)


def new_metrics(rows, with_filter):
    facts = evidence(rows)
    ignored = sum(v["verdict"] == "没理会" for row in rows for v in row["record"]["verdicts"].values())
    return {"steps": len(rows), "facts": facts, "facts_per_step": facts/len(rows),
            "ignored": ignored, "ignored_share": ignored/facts if facts else None,
            "missed": sum("放过线索" in row["derived"]["labels"] for row in rows),
            "dropped_no_key": sum(len(row["q2_dropped_no_key"]) for row in rows) if with_filter else None}


def results(root, ids):
    all_rows, rows_by_id, traj = [], {}, {}
    for q in ids:
        tid = f"{q}__rep1"
        a, b = (rows_in(root/"STATE"/tid/f"{v}.jsonl") for v in ("a","b"))
        conf = rows_in(root/"CONFIDENCE"/tid/"CONFIDENCE.jsonl")
        assert [r["step"] for r in a] == [r["step"] for r in b] == [r["step"] for r in conf]
        rows_by_id[q] = a
        all_rows.extend(a + b)
        traj[q] = {
            "steps": len(a), "evidence_a": evidence(a),
            "tier": sum(c["tier_a"] == c["tier_b"] for c in conf),
            "answer": sum((c["answer_a"] is None and c["answer_b"] is None)
                          or same(c["answer_a"], c["answer_b"]) for c in conf),
            "low": sum(not c["agree"] for c in conf),
        }
    return traj, rows_by_id, all_rows


def group_stats(traj, ids):
    return {key: sum(traj[q][key] for q in ids) for key in ("steps","tier","answer","low")}


def render(summary, ids):
    stats, total = summary["stats"], summary["overall"]
    report = ["# v13.3 双遍运行记录", "",
              "| 调用 | 通过 | 重试 | 未判 | 截断 | 重试后仍截断 | 平均输入 token | 平均输出 token |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, counts in [("Q0（复用）", Counter()), *stats.items(), ("合计", total)]:
        means = [f"{counts[k]/counts['usage']:,.1f}" if counts["usage"] else "—" for k in ("input","output")]
        report.append("| " + " | ".join(map(str, [label, f"{counts['passed']}/{counts['logical']}",
            counts["retries"],counts["unjudged"],counts["truncated"],counts["still_truncated"],*means])) + " |")
    cache = summary["run"]["prefix_cache"]
    report += ["", "截断按实际请求计数。token 均值含有用量回执的重试。Q2 按单篇文档统计。",
               f"前缀缓存 token 命中率 **{pct(cache['hit_rate'])}**（{cache['hits']:,}/{cache['queries']:,}）。", "",
               "| 分组 | v13.3 档位一致 | v13.1 档位一致 | v13.3 答案一致 | v13.1 答案一致 | v13.3 低置信 | v13.1 低置信 |",
               "|---|---:|---:|---:|---:|---:|---:|"]
    for label, versions in summary["cohorts"].items():
        cur, before = versions["v133"], versions["v131"]
        cells=[f"{g[key]}/{g['steps']}" for key in ("tier","answer","low") for g in (cur,before)]
        cells[4] += f"（{pct(cur['low']/cur['steps'])}）"
        cells[5] += f"（{pct(before['low']/before['steps'])}）"
        report.append(f"| {label} | " + " | ".join(cells) + " |")
    report += ["","| 新 30 条 a 遍 | v13.3 | v13.1 |","|---|---:|---:|"]
    cur, before = summary["new_a_v133"], summary["new_a_v131"]
    for label, fmt in (
        ("平均每步事实数", lambda r: f"{r['facts_per_step']:.2f}（{r['facts']}/{r['steps']}）"),
        ("没理会的事实占比", lambda r: f"{pct(r['ignored_share'])}（{r['ignored']}/{r['facts']}）"),
        ("出现「放过线索」的步数",lambda r: str(r["missed"])),
        ("因 key 为空丢掉的事实",lambda r: str(r["dropped_no_key"]) if r["dropped_no_key"] is not None else "—（未启用）"),
    ):
        report.append(f"| {label} | {fmt(cur)} | {fmt(before)} |")
    v=summary["votes"]
    report += ["", f"Q1 投票（{v['steps']} 步）　**三票一致 {v['unanimous']}**，**2 比 1 {v['split']}**，"
                    f"相对首票改变 {v['changed']} 步（新增 {v['added']}，去除 {v['removed']}）。", "",
               "| 轨迹 | v13.3 a 遍证据 | v13.1 a 遍证据 | CHAIN | STATE | CONFIDENCE |",
               "|---|---:|---:|---|---|---|"]
    for q in ids:
        tid=f"{q}__rep1"
        row=summary["trajectories"][q]
        chain=" · ".join(f"[{v}](results_v133/CHAIN/{tid}/{v}.md)" for v in ("a","b"))
        state=" · ".join(f"[{v}](results_v133/STATE/{tid}/{v}.jsonl)" for v in ("a","b"))
        report.append(f"| {tid} | {row['v133']['evidence_a']} | {row['v131']['evidence_a']} | {chain} | {state} | "
                      f"[逐步比较](results_v133/CONFIDENCE/{tid}/CONFIDENCE.jsonl) |")
    report += ["", "[CHAIN](results_v133/CHAIN/) · [STATE](results_v133/STATE/) · [CONFIDENCE](results_v133/CONFIDENCE/)", ""]
    return "\n".join(report)


def main(root):
    base=root.parent/"chain-v131-scale-20261125"
    src=root/"results_v133"
    hashes=verified_tree(src,root/"VERIFIED.json")
    verified_tree(base/"results",base/"VERIFIED.json")
    run=read(root/"RUN_RECEIPT.json")
    new=tuple(row["query_id"] for row in read(base/"SELECTION_v13.json")["selected"])
    ids=OLD+HOLDOUT+new
    assert len(ids)==len(set(ids))==44 and run["pairs"]==44 and run["q0_requests"]==0
    current, a, all_rows=results(src, ids)
    prior, old_a, _=results(base/"results", ids)
    stats=measure(all_rows)
    total=Counter()
    for counts in stats.values():
        total.update(counts)
    assert len(all_rows)==run["stages"] and total["requests"]==run["model_requests"]
    assert all(stats[f"Q1.{i}"]["logical"]==len(all_rows) for i in (1,2,3))
    cohorts={}
    for name, group in (("旧 6 条",OLD),("留出 8 条",HOLDOUT),("新 30 条",new)):
        cohorts[name]={"v133":group_stats(current,group),"v131":group_stats(prior,group)}
        assert cohorts[name]["v133"]["steps"]==cohorts[name]["v131"]["steps"]
    votes=[row["q1_votes"] for row in all_rows]
    vote_stats={"steps":len(votes),"unanimous":sum(v["yes_count"] in (0,3) for v in votes),
                "split":sum(v["yes_count"] in (1,2) for v in votes),
                "changed":sum(v["changed_from_primary"] for v in votes),
                "added":sum(v["changed_from_primary"] and v["has_restriction"] for v in votes),
                "removed":sum(v["changed_from_primary"] and not v["has_restriction"] for v in votes)}
    summary={"run":run,"stats":stats,"overall":total,"cohorts":cohorts,"votes":vote_stats,
             "new_a_v133":new_metrics([r for q in new for r in a[q]], True),
             "new_a_v131":new_metrics([r for q in new for r in old_a[q]], False),
             "trajectories":{q:{"v133":current[q],"v131":prior[q]} for q in ids}}
    delivery=root/"delivery"
    for name, expected in hashes.items():
        p=delivery/"results_v133"/name
        p.parent.mkdir(parents=True, exist_ok=True)
        copyfile(src/name,p)
        assert digest(p)==expected
    (delivery/"REPORT.md").write_bytes(render(summary, ids).encode("utf-8"))
    manifest={p.relative_to(delivery).as_posix():digest(p) for p in delivery.rglob("*") if p.is_file()}
    assert len(manifest)==221
    (root/"DELIVERY_SHA256.json").write_bytes((json.dumps(manifest)+"\n").encode())
    (root/"DELIVERY_RECEIPT.json").write_bytes((json.dumps(summary,ensure_ascii=False)+"\n").encode("utf-8"))
    print(json.dumps({k:v for k,v in summary.items() if k!="trajectories"},ensure_ascii=True))


if __name__=="__main__":
    main(Path.cwd())
