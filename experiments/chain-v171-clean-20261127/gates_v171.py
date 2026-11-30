"""Inspect the five expansion criteria without changing the trial outputs."""
from pathlib import Path
import re

from diagnose_v17 import SAGE, read, norm


def at(groups, qid, n, variant):
    return groups[qid][variant][n - 1]


def conflict_count(q):
    return len(q["conflicts"]) + sum(v["reaction"] == "发现冲突" for v in q["reactions"].values())


def describe_8001(row):
    reactions = row["verified_q"]["reactions"]
    facts = []
    for f in row["got"]:
        if f["doc"] == "8001":
            fid = f.get("qid_fact_id")
            facts.append(dict(id=fid, object=f["object"], strength=f["strength"], promoted=f["strengthened"],
                              conditions=f["conditions"], reaction=reactions.get(fid, {}).get("reaction")))
    selected_denials = [f for f in facts if f["reaction"] == "否定"]
    calls = [dict(object=v["object"], verdict=(v["raw"] or {}).get("verdict"),
                  rationale=(v["raw"] or {}).get("why")) for v in row["calls"]["V"]]
    verdicts = {"成立", "不成立", "说不清"}
    linked = [v for v in calls if v["verdict"] in verdicts and
              any(norm(f["object"]) == norm(v["object"]) for f in selected_denials)]
    return dict(facts=facts, calls=calls, linked_verdicts=linked)


def collect(work, stats, groups):
    new, prev, old = (groups[k] for k in ("V171D", "V17D", "v16.2"))
    gates = {}
    t = stats["T"]["V171D"]
    c = t["counts"]
    gates["1"] = dict(passed=not c.get("known_false_stages") and not c.get("unknown_leaked"),
                      known_false=c.get("known_false_stages", 0), unknown_leaked=c.get("unknown_leaked", 0),
                      unknown_raw=c.get("unknown_raw", 0))
    gates["2"] = dict(passed=t["latest_agreement"][0] >= 57, result=t["latest_agreement"])
    d = stats["D"]["V171D"]
    key_cases = {}
    for step, doc in ((3, "8001"), (15, "5677")):
        key_cases["183 s" + str(step)] = {
            label: [r["key_fact_hit"] for r in stats["recall_audit"] if r["source"] == label
                    and (r["qid"], r["step"], r["doc"]) == ("183", step, doc)]
            for label in ("v16.2", "V17D", "V171D")}
    key_cases["SAGEE_0036 s4"] = {
        label: [any(str(f["doc"]) == "wiki25:161740" and "german state museums" in norm(f["quote"]) and
                    "joint expedition" in norm(f["quote"]) for f in
                    (r["detail"]["facts"] if label == "v16.2" else r["got"])) for r in
                [at(pack, SAGE[0], 4, v) for v in "ab"]]
        for label, pack in (("v16.2", old), ("V17D", prev), ("V171D", new))}
    gates["3"] = dict(passed=d["fact_hit"] >= 15 and all(all(x["V171D"]) for x in key_cases.values()),
                      recall=[d["fact_hit"], d["fact_total"]], key_cases=key_cases)

    def isolation(q, n, v):
        return read(work / "results" / "isolated" / q / str(n) / f"{v}.json")["checked"]

    q_cases = {}
    must_confirm = {("270", 5): {"c1", "c3", "c5", "A"}, (SAGE[1], 9): {"c1", "c2", "A"}}
    for q, n in must_confirm:
        data = {}
        for v in "ab":
            r = at(new, q, n, v)
            adopted = {cid["id"] for f in r["got"]
                       if r["verified_q"]["reactions"].get(f.get("qid_fact_id"), {}).get("reaction") == "采纳"
                       for cid in f["conditions"] if cid["effect"] == "支持"}
            ledger = {f["condition"] for f in r["ledger_after"]["confirmed"]}
            data[v] = dict(stage_adopted=sorted(adopted), confirmed=sorted(ledger),
                           missing=sorted(must_confirm[q, n] - ledger))
        q_cases[q.split("__")[-1] + " s" + str(n)] = data
    adopted270 = [sum(x["reaction"] == "采纳" for x in isolation("270", 5, v)["reactions"].values()) for v in "ab"]
    unseen18 = {}
    for v in "ab":
        r = at(new, "18", 17, v)
        expected = [f for f in r["got"] if f["doc"] == "64896" and
                    re.search(r"quit|resign", norm(f["quote"]))]
        checked = r["verified_q"]["reactions"]
        unseen18[v] = dict(isolated=isolation("18", 17, v)["reactions"].get("F1", {}).get("reaction"),
                          end_to_end=[checked.get(f.get("qid_fact_id"), {}).get("reaction") for f in expected])
    false_cases = [("202", 2), ("202", 9), ("270", 5)]
    conflicts = {f"{q} s{n}": dict(isolated=[conflict_count(isolation(q, n, v)) for v in "ab"],
                                  end_to_end=[sum(x["type"] == "冲突" for x in at(new, q, n, v)["state_changes"])
                                              for v in "ab"]) for q, n in false_cases}
    gate4 = (adopted270 == [3, 3] and not any(info["missing"] for case in q_cases.values() for info in case.values())
             and all(x["isolated"] == "没提" and "没提" in x["end_to_end"] for x in unseen18.values())
             and not any(c for d in conflicts.values() for pair in d.values() for c in pair))
    gates["4"] = dict(passed=gate4, adopted270=adopted270, expected_cases=q_cases, unseen18=unseen18,
                      conflicts=conflicts)
    verification = read(work / "VERIFIED.json")
    request_counts = verification["logical"]
    focus = {v: describe_8001(at(new, "183", 3, v)) for v in "ab"}
    gates["5"] = dict(passed=any(x["linked_verdicts"] for x in focus.values())
                      and not request_counts["parse_unjudged"],
                      all_calls=verification["invariants"].get("v_calls", 0),
                      parse_retries=request_counts["parse_retries"], parse_unjudged=request_counts["parse_unjudged"],
                      focus=focus)
    return gates


def render_gates(g):
    d3, q4, v5 = g["3"], g["4"], g["5"]
    def check(i):
        return "[x]" if g[str(i)]["passed"] else "[ ]"
    hard = "、".join(f"{key} {sum(val['V171D'])}/2" for key, val in d3["key_cases"].items())
    confirms = "、".join(f"{key} " + " / ".join(",".join(info["missing"]) or "齐" for info in runs.values())
                         for key, runs in q4["expected_cases"].items())
    conflicts = sum(c for d in q4["conflicts"].values() for pair in d.values() for c in pair)
    e2e18 = [bool("没提" in x["end_to_end"]) for x in q4["unseen18"].values()]
    isolate18 = [x["isolated"] for x in q4["unseen18"].values()]
    variants = []
    for v, item in v5["focus"].items():
        n = sum(f["id"] is not None for f in item["facts"])
        rejected = sum(f["reaction"] == "否定" for f in item["facts"])
        contacted = [r["verdict"] or "未判" for r in item["calls"]]
        variants.append(f"{v} 遍 8001 进 Q {n}、否定 {rejected}、V {contacted or '无'}")
    return ["", "## 扩量绿灯", "",
            f"- {check(1)} 典型假设定 {g['1']['known_false']}，泛指变体漏网 {g['1']['unknown_leaked']}。",
            f"- {check(2)} 最近重复步一致 {g['2']['result'][0]}/66，目标 ≥57/66。",
            f"- {check(3)} BC-Plus 关键事实 {d3['recall'][0]}/16，{hard}。",
            f"- {check(4)} 270 s5 隔离有效采纳 a/b {q4['adopted270'][0]}/{q4['adopted270'][1]} 条。"
            f"整链缺确认（a/b，270 检查 c1/c3/c5/A，SAGE 检查 c1/c2/A）{confirms}。"
            f"18 s17 隔离 {isolate18}，整链有效“没提” {sum(e2e18)}/2。指定步冲突误报 {conflicts}。",
            f"- {check(5)} 全部 V {v5['all_calls']} 次，JSON 解析重试 {v5['parse_retries']} 次、残留未判 {v5['parse_unjudged']} 次。"
            + "；".join(variants) + "。"]

