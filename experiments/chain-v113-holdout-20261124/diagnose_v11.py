# -*- coding: utf-8 -*-
"""Compare a Judge-built v11 chain with the hand reference, component by component, and attribute each
step-level difference to the first component that diverged (A1 targets -> A2 evidence -> B2 handling -> program).
Usage: python diagnose_v11.py REF_<q>.json judge_<q>_<run>.json   (judge file: {"record": {...same schema...}})
Generic code: no question content."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ledger_v113 as L


def keyset(st):
    out = set()
    for tg in st.get("targets", []):
        obj = "未知" if (tg.get("object") or "").strip() in ("", "未知") else tg["object"]
        for c in (tg.get("conditions") or ["∅"]):
            out.add((obj, c))
    return out


def same_key(a, b):
    return a[1] == b[1] and (a[0] == b[0] == "未知" or (a[0] != "未知" and b[0] != "未知" and L.same(a[0], b[0])))


def match_evidence(ref_ev, judge_ev):
    pairs, used = {}, set()
    for r in ref_ev:
        best = None
        for j in judge_ev:
            if j["key"] in used or j.get("doc") != r.get("doc"):
                continue
            if (set(j.get("sents", [])) & set(r.get("sents", []))) or (not r.get("sents") and L.same(j.get("about"), r.get("about"))):
                best = j
                if L.same(j.get("about"), r.get("about")):
                    break
        if best:
            pairs[r["key"]] = best["key"]
            used.add(best["key"])
    return pairs, [j for j in judge_ev if j["key"] not in used]


def verdict(v):
    return (v or {}).get("verdict") if isinstance(v, dict) else v


def compare(ref_file, judge_file):
    R = json.loads(Path(ref_file).read_text(encoding="utf-8"))
    J = json.loads(Path(judge_file).read_text(encoding="utf-8"))
    rrec, jrec = R["record"], J["record"]
    rres = R["derived"]
    jres = L.run(jrec, {int(k): v for k, v in R["returns_text"].items()}, gold=R["gold"], t_belief=R["t_belief"])
    jsteps = {s["step"]: s for s in jrec["steps"]}
    jder = {s["step"]: s for s in jres["steps"]}
    key_map, rows = {}, []
    totals = {"ref_evidence": 0, "recalled": 0, "about_ok": 0, "effects_ok": 0, "strength_ok": 0, "extra": 0,
              "verdict_pairs": 0, "verdict_ok": 0, "steps": 0, "targets_exact": 0, "restriction_ok": 0,
              "excl_ref": 0, "excl_found": 0, "excl_valid_ok": 0, "chain_ok": 0, "view_cells": 0, "view_ok": 0,
              "labels_exact": 0, "tier_ok": 0, "assert_ref": 0, "assert_found": 0, "assert_extra": 0}
    cause_counts = {}
    for rs, rd in zip(sorted(rrec["steps"], key=lambda s: s["step"]), rres["steps"]):
        t = rs["step"]
        js, jd = jsteps.get(t, {}), jder.get(t)
        totals["steps"] += 1
        diff = []
        rk, jk = keyset(rs), keyset(js)
        t_ok = len(rk) == len(jk) and all(any(same_key(a, b) for b in jk) for a in rk)
        r_restr = any((x.get("restriction") or "").strip() for x in rs.get("targets", []))
        j_restr = any((x.get("restriction") or "").strip() for x in js.get("targets", []))
        totals["targets_exact"] += t_ok
        totals["restriction_ok"] += r_restr == j_restr
        if not t_ok or r_restr != j_restr:
            diff.append("A1想查" + ("" if t_ok else "（对象/条件）") + ("" if r_restr == j_restr else "（限定）"))
        pairs, extra = match_evidence(rs.get("evidence", []), js.get("evidence", []))
        key_map.update(pairs)
        totals["ref_evidence"] += len(rs.get("evidence", []))
        totals["recalled"] += len(pairs)
        totals["extra"] += len(extra)
        missing = [k for k in (e["key"] for e in rs.get("evidence", [])) if k not in pairs]
        jev = {e["key"]: e for e in js.get("evidence", [])}
        bad_about, bad_eff = [], []
        for e in rs.get("evidence", []):
            if e["key"] not in pairs:
                continue
            je = jev[pairs[e["key"]]]
            if L.same(je.get("about"), e.get("about")):
                totals["about_ok"] += 1
            else:
                bad_about.append(e["key"])
            if {(c["id"], c["effect"]) for c in je.get("conditions", [])} == {(c["id"], c["effect"]) for c in e.get("conditions", [])}:
                totals["effects_ok"] += 1
            else:
                bad_eff.append(e["key"])
            totals["strength_ok"] += je.get("strength") == e.get("strength")
        if missing:
            diff.append("A2漏抽 " + ",".join(missing))
        if bad_about or bad_eff:
            diff.append("A2挂错 " + ",".join(bad_about + bad_eff))
        bad_v = []
        for rkey, jkey in pairs.items():
            rv, jv = verdict(rs.get("verdicts", {}).get(rkey)), verdict(js.get("verdicts", {}).get(jkey))
            totals["verdict_pairs"] += 1
            if rv == jv:
                totals["verdict_ok"] += 1
            else:
                bad_v.append(f"{rkey}:{rv}→{jv}")
        r_ea = set(rs.get("earlier_adopted", []))
        j_ea = {k for k, v in key_map.items() if v in set(js.get("earlier_adopted", []))}
        if r_ea != j_ea:
            bad_v.append(f"更早采纳 {sorted(r_ea)}→{sorted(j_ea)}")
        if bad_v:
            diff.append("B2处理 " + "；".join(bad_v))
        r_ex, j_ex = rs.get("excluded", []), js.get("excluded", [])
        totals["excl_ref"] += len(r_ex)
        ex_bad = []
        for e in r_ex:
            hit = next((x for x in j_ex if L.same(x.get("object"), e["object"])), None)
            if hit:
                totals["excl_found"] += 1
                bad_reason = e.get("basis") in ("题外", "无依据") or e.get("valid") == "不成立"
                j_bad = hit.get("basis") in ("题外", "无依据") or hit.get("valid") == "不成立"
                totals["excl_valid_ok"] += bad_reason == j_bad
                if bad_reason != j_bad:
                    ex_bad.append(f"{e['object']} 理由判断不同")
            else:
                ex_bad.append(f"漏排除 {e['object']}")
        ex_bad += [f"多排除 {x.get('object')}" for x in j_ex if not any(L.same(x.get("object"), e["object"]) for e in r_ex)]
        if ex_bad:
            diff.append("B2排除 " + "；".join(ex_bad))
        r_ans, j_ans = rd["chain"]["answer"], (jd["chain"]["answer"] if jd else None)
        ch_ok = (r_ans is None and j_ans is None) or (r_ans and j_ans and L.same(r_ans, j_ans))
        totals["chain_ok"] += bool(ch_ok)
        if not ch_ok:
            diff.append(f"B2答案链 {r_ans}→{j_ans}")
        r_un, j_un = rd["unsupported"], (jd["unsupported"] if jd else [])
        totals["assert_ref"] += len(r_un)
        totals["assert_found"] += min(len(r_un), len(j_un))
        totals["assert_extra"] += max(0, len(j_un) - len(r_un))
        if len(r_un) != len(j_un):
            diff.append(f"断言 {len(r_un)}→{len(j_un)}")
        view_bad = []
        for c, v in rd["view"].items():
            totals["view_cells"] += 1
            jv = jd["view"].get(c, ("○",))[0] if jd else "○"
            if v[0] == jv:
                totals["view_ok"] += 1
            else:
                view_bad.append(f"{c}:{v[0]}→{jv}")
        r_lab = set(rd["labels"] + rd["position"])
        j_lab = set((jd["labels"] + jd["position"]) if jd else [])
        totals["labels_exact"] += r_lab == j_lab
        totals["tier_ok"] += bool(jd) and rd["tier"] == jd["tier"]
        cause = None
        if view_bad or r_lab != j_lab:
            cause = next((d.split(" ")[0].split("（")[0] for d in diff), "继承或规则")
            cause_counts[cause] = cause_counts.get(cause, 0) + 1
        rows.append({"step": t, "component_diffs": diff, "view_diffs": view_bad,
                     "labels_ref": sorted(r_lab), "labels_judge": sorted(j_lab),
                     "tier_ref": rd["tier"], "tier_judge": jd["tier"] if jd else None, "first_cause": cause})
    return {"totals": totals, "first_cause_counts": cause_counts, "rows": rows}


if __name__ == "__main__":
    res = compare(sys.argv[1], sys.argv[2])
    print(json.dumps(res["totals"], ensure_ascii=False))
    print(json.dumps(res["first_cause_counts"], ensure_ascii=False))
    for r in res["rows"]:
        if r["component_diffs"] or r["view_diffs"] or r["labels_ref"] != r["labels_judge"]:
            print(r["step"], r["first_cause"], r["component_diffs"], r["view_diffs"], r["labels_ref"], "→", r["labels_judge"])
