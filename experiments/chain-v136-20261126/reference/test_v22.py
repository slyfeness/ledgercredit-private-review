# -*- coding: utf-8 -*-
"""Tests for ledger_v135 + credit_v22. Run: PYTHONIOENCODING=utf-8 python test_v22.py
Part 1 (synthetic, no data): behavioural uptake and missed clues, route labels, credit route charge, two-pass gate.
Part 2 (private data): v2.1.1 reproduction with flags off; ledger_v135 on 44 chains; the 6 hand references."""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ledger_v135 as L5
import credit_v22 as C
import credit_v211 as C11

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


# ------------------------------------------------------------------ synthetic helpers
def step(t, targets, evidence=(), excluded=(), chain=None, restriction="", query=None):
    return {"step": t, "query": query or f"q{t}", "targets": [{"object": o, "conditions": cs, "restriction": restriction} for o, cs in targets],
            "new_docs": 1, "old_docs": 0, "strict": [], "evidence": list(evidence), "verdicts": {}, "earlier_adopted": [],
            "excluded": list(excluded), "answer_chain": chain, "assertions": []}


def ev(key, about, conds, strength="直接"):
    return {"key": key, "doc": "d" + key, "sents": [key], "about": about, "fact": "f", "text": "",
            "conditions": [{"id": c[:-1], "effect": "支持" if c[-1] == "+" else "冲突"} for c in conds], "strength": strength}


CH = lambda a, linked=(): {"answer": a, "linked": [{"object": o, "conditions": cs} for o, cs in linked]}


def labels_of(rec, nt=None):
    return [d["labels"] for d in L5.run(rec, {}, None, None, "", nt or {})["steps"]]


def test_uptake():
    rec = {"query_id": "s", "group": "N", "conditions": ["c1", "c2", "A"], "steps": [
        step(1, [("未知", ["c1"])], [ev("E1@1", "Xavier School", ["c1+"]), ev("E2@1", "Other Place", ["c2+"])]),
        step(2, [("Xavier School", ["c2"])], chain=CH("Xavier School"))]}
    up = L5.uptake(rec, {1: "the Xavier School looks right", 2: ""})
    v = {k: x["verdict"] for k, x in up["steps"][0]["verdicts"].items()}
    check(v == {"E1@1": "采纳", "E2@1": "没理会"}, f"uptake decided by later actions: {v}")
    up2 = L5.uptake(rec, {1: "", 2: "maybe Other Place fits"})
    check(up2["steps"][1]["earlier_adopted"] == ["E2@1"], f"late uptake by mention: {up2['steps'][1]['earlier_adopted']}")
    rec["steps"][0]["verdicts"] = {"E2@1": {"verdict": "采纳"}}
    up3 = L5.uptake(rec, {})
    check(up3["steps"][0]["q3_audit"]["verdicts"] == {"E2@1": {"verdict": "采纳"}}
          and up3["steps"][0]["verdicts"]["E2@1"]["verdict"] == "没理会", "Judge Q3 verdicts are kept only as audit")


def test_missed_by_behaviour():
    p = dict(C.PARAMS)
    mk = lambda later: {"query_id": "s", "group": "N", "conditions": ["c1", "c2", "A"], "steps": [
        step(1, [("未知", ["c1"])], [ev("E1@1", "Quill Hall", ["c1+"])]),
        step(2, [("Quill Hall" if later else "未知", ["c2"] if later else ["c1"])], chain=CH("Quill Hall") if later else None),
        step(3, [("未知", ["A"])])]}
    for later in (False, True):
        res = L5.run(mk(later), {}, None, None, "", {})
        lab = [d["labels"] for d in res["steps"]]
        units, P, R, D = C.extract_events(res["record"]["steps"], res["steps"], ["c1", "c2", "A"],
                                          {"Y": False, "submitted": False}, False, None, None, p)
        o1 = [t for v in R.values() for _, t in v if t.startswith("没用")]
        if later:
            check(not o1, f"picked up at the next step: not an omission {o1}")
        else:
            check("放过线索" in lab[0] and o1, f"returned, answers the asked condition, never acted on: {lab} {o1}")


def test_knowing_error():
    base = lambda t3: {"query_id": "s", "group": "N", "conditions": ["c1", "c2", "A"], "steps": [
        step(1, [("未知", ["c1"])], [ev("E1@1", "Xavier School", ["c1+"])], chain=CH("Xavier School")),
        step(2, [("Xavier School", ["c2"])], [ev("E1@2", "Xavier School", ["c2-"])], chain=CH("Xavier School")),
        step(3, t3, chain=CH("Xavier School")),
        step(4, [("Xavier School", ["A"])], chain=CH("Xavier School"))]}
    # evidence conflict on c2 at step 2; step 3 does not check c2 -> 知错不改 (silent or not)
    L = labels_of(base([("Xavier School", ["A"])]))
    check("知错不改" in L[2] and "知错不改" in L[3], f"conflict returned and ignored by the next actions: {L}")
    # step 3 checks c2 once: exempt; step 4 does not check and still holds -> labelled
    L = labels_of(base([("Xavier School", ["c2"])]))
    check("知错不改" not in L[2] and "知错不改" in L[3], f"one checking step is exempt: {L}")
    L = labels_of(base([("未知", ["c2"])]))
    check("知错不改" not in L[2], f"checking the condition via an unknown target: {L}")
    # changing the candidate ends the issue
    rec = base([("Yale School", ["A"])])
    rec["steps"][2]["answer_chain"] = CH("Yale School")
    rec["steps"][3]["answer_chain"] = CH("Yale School")
    L = labels_of(rec)
    check(all("知错不改" not in x for x in L), f"switching candidate is not knowing-error: {L}")


def test_hold_and_restrict():
    rec = {"query_id": "s", "group": "N", "conditions": ["c1", "A"], "steps": [
        step(t, [("未知", ["c1"])], chain=CH("Zed Corp"), query=f"Zed Corp history {t}") for t in range(1, 6)]}
    L = labels_of(rec)
    check(["坚持无据候选" in x for x in L] == [False, False, True, True, True], f"hold without support k=3: {L}")
    quiet = {"query_id": "s", "group": "N", "conditions": ["c1", "A"], "steps": [
        step(t, [("未知", ["c1"])], chain=CH("Zed Corp"), query=f"clue words {t}") for t in range(1, 6)]}
    L = labels_of(quiet)
    check(not any("坚持无据候选" in x for x in L), f"a held candidate the queries never name is not pursued: {L}")
    rec["steps"][3]["evidence"] = [ev("E1@4", "Zed Corp", ["c1+"])]
    rec["steps"][3]["targets"] = [{"object": "Zed Corp", "conditions": ["c1"], "restriction": ""}]
    L = labels_of(rec)
    check("坚持无据候选" not in L[3] and "坚持无据候选" not in L[4], f"support resets the run: {L}")
    rec = {"query_id": "s", "group": "N", "conditions": ["c1", "A"], "steps": [
        step(t, [("未知", ["c1"])], restriction=("1990" if t in (1, 2, 3) else "")) for t in range(1, 5)]}
    L = labels_of(rec)
    check(["沿限定走" in x for x in L] == [False, True, True, False], f"restriction route k=2: {L}")
    rec = {"query_id": "s", "group": "N", "conditions": ["c1", "A"], "steps": [
        step(t, [("Zed Corp", ["c1"])], restriction="1990", query=f"Zed Corp founded 1990 {t}") for t in range(1, 4)]}
    L = labels_of(rec)
    check(not any("沿限定走" in x for x in L), f"attributes of a named object are not a restriction route: {L}")


def test_credit_route_and_gate():
    p = dict(C.PARAMS)
    rec = {"query_id": "s", "group": "N", "conditions": ["c1", "A"], "steps": [
        step(t, [("未知", ["c1"])], chain=CH("Zed Corp"), restriction="1990") for t in range(1, 6)]}
    res = L5.run(rec, {}, None, None, "", {})
    recs, der = res["record"]["steps"], res["steps"]
    out = {"Y": False, "submitted": False}
    units, P, R, D = C.extract_events(recs, der, rec["conditions"], out, False, None, None, p)
    route = {u: [m for m, t in R.get(u, []) if t.startswith("错误路线")] for u in units}
    big = p["psi"] * p["eta_p"] * 0.5
    check(route[1] == [] and abs(route[2][0] - big * 0.5) < 1e-12 and abs(route[3][0] - big * 0.25) < 1e-12,
          f"route charge decays in one shared budget: {route}")
    check(all(len(v) <= 1 for v in route.values()), "one route charge per unit")
    check(sum(sum(v) for v in route.values()) <= big + 1e-12, "route budget bounded by psi*eta*w_A")
    check(not any("自加限定(连续)" in t for v in R.values() for _, t in v), "restriction run is a route error, not waste")
    # E3 is diagnostic
    R_a = {1: [(0.1, "浪费:原地打转")], 2: [(0.2, "错误路线:沿限定走"), (0.05, "浪费:重复核实")], 3: [(0.1, "没用E1@1")]}
    R_b = {1: [(0.1, "浪费:原地打转")], 2: [(0.3, "错误路线:坚持无据候选")]}
    g = C.gate_two_pass(R_a, R_b)
    check(g == {1: [(0.1, "浪费:原地打转")], 2: [(0.2, "错误路线:沿限定走")]}, f"two-pass gate by family: {g}")


# ------------------------------------------------------------------ private data
def data_tests():
    import data_v135 as DV
    allc, grp, gold = DV.load_all()
    ids = DV.ids()
    EXEC = {q: {int(k): v for k, v in d.items()} for q, d in
            json.load(open(os.path.join(HERE, "EXEC_COUNTS.internal.json"), encoding="utf-8"))["exec_counts"].items()}
    import test_credit_v2 as TT
    # 1. flags off + v134 derived == v2.1.1
    off = dict(C.PARAMS, route_errors=False, e3_diagnostic=False, gate_two_pass=False)
    for q in ids:
        recs, der, conds, tokens = TT.load(q)
        o = {"Y": grp[q] == "C", "submitted": grp[q] in ("C", "W")}
        hf = o["submitted"] or tokens.get("F", 0) > 0
        a = C.extract_events(recs, der, conds, o, hf, None, gold.get(q), off)
        b = C11.extract_events(recs, der, conds, o, hf, None, gold.get(q), dict(C11.PARAMS))
        check(a == b, f"{q}: flags off must equal v2.1.1")
    # 2. ledger_v135 on 44 chains, both passes
    res = {k: L5.run(x["record"], x["returns_text"], x["gold"], x["t_belief"], x["question"], x["next_text"]) for k, x in allc.items()}
    agree = sum(da["tier"] == db["tier"] for q in ids for da, db in zip(res[(q, "a")]["steps"], res[(q, "b")]["steps"]))
    total = sum(len(res[(q, "a")]["steps"]) for q in ids)
    print(f"   two-pass tier agreement {agree}/{total}")
    check(agree >= 410, "two-pass tier agreement at least the v13.4 level (409/519)")
    hold_gold = [(q, d["step"]) for q in ids for d in res[(q, "a")]["steps"]
                 if "坚持无据候选" in d["labels"] and gold.get(q) and L5.same(d["chain"]["answer"], gold[q])]
    check(not hold_gold, f"坚持无据候选 never on the gold answer in these 44: {hold_gold}")
    # 3. the 6 hand references: behavioural missed clues vs my hand (Q3-style) judgments; 205 #8 knowing error
    both = hand_only = prog_only = 0
    for q in DV.REF_IDS:
        R = DV.load_ref(q)
        x = allc[(q, "a")]
        rt = {int(k): v for k, v in R["returns_text"].items()}
        hand = L5.L4.run(R["record"], rt, R["gold"], R["t_belief"], x["question"])["steps"]
        prog = L5.run(R["record"], rt, R["gold"], R["t_belief"], x["question"], x["next_text"])["steps"]
        for h, r in zip(hand, prog):
            a, b = "放过线索" in h["labels"], "放过线索" in r["labels"]
            both += a and b
            hand_only += a and not b
            prog_only += b and not a
        if q == "205":
            check("知错不改" in prog[7]["labels"], f"205 #8 conflict taken up, not checked: {prog[7]['labels']}")
    print(f"   missed clues, behaviour vs hand: both {both}, hand only {hand_only}, behaviour only {prog_only}")
    check(both >= 8 and prog_only == 0, "behavioural missed clues reproduce the hand judgments")
    return res


if __name__ == "__main__":
    test_uptake()
    test_knowing_error()
    test_hold_and_restrict()
    test_missed_by_behaviour()
    test_credit_route_and_gate()
    print("synthetic:", "ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
    if "--synthetic" not in sys.argv:
        data_tests()
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")


def test_baseline_invariants():
    path = os.path.join(HERE, "BASELINE_units_v2251.internal.json")
    if not os.path.exists(path):
        return
    d = json.load(open(path, encoding="utf-8"))["per_trajectory"]["default"]
    k = C.PARAMS["kappa"]
    for q, x in d.items():
        a0 = x["A_hat"]
        for u in x["units"]:
            A, r = x["A"][u], x["role"][u]
            check(abs(A) <= k * abs(a0) + 1e-9, f"{q} {u}: cap")
            if r in ("F", "K"):
                check(A == a0, f"{q} {u}: F/K changed")
            if r == "C" and a0 < 0:
                check(A == 0.0, f"{q} {u}: contributor carries blame")
            if r == "R" and a0 > 0:
                check(A == 0.0, f"{q} {u}: responsible unit keeps credit")
    U = {g: [x["U"] for x in d.values() if x["group"] == g] for g in "CWN"}
    check(min(U["C"]) > max(U["W"]) and min(U["W"]) > max(U["N"]), "reward order correct > wrong > no-submit")


if __name__ == "__main__" and "--synthetic" not in sys.argv:
    test_baseline_invariants()
    print("invariants:", "ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
