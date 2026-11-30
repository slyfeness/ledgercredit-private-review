# -*- coding: utf-8 -*-
"""Synthetic tests for ledger_v14 (no dataset content; names are invented). Run: PYTHONIOENCODING=utf-8 python test_v14.py
Each case mirrors a shape seen in the hand-written ideal chains."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_v14 as L

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


CONDS = ["c1", "c2", "c3", "A"]


def ev(key, about, conds, strength="直接", broad="否"):
    return {"key": key, "doc": "d" + key, "about": about, "fact": "f", "strength": strength, "broad": broad,
            "conditions": [{"id": c[:-1], "effect": "支持" if c[-1] == "+" else "冲突"} for c in conds]}


def step(t, query, targets=(), evidence=(), v14=None, restriction=""):
    return {"step": t, "query": query, "targets": [{"object": o, "conditions": cs, "restriction": restriction} for o, cs in targets],
            "evidence": list(evidence), "v14": v14 or {}}


def run(steps, nt, tb=None, q="the question mentions a school founded in the 1990s and some award"):
    rec = {"query_id": "s", "group": "N", "conditions": CONDS, "steps": steps}
    return [d["labels"] for d in L.run(rec, tb or {}, nt, q)["steps"]], L.run(rec, tb or {}, nt, q)["steps"]


def T(type_, obj="", cond="", quote="", fact=None, reason="", handling=""):
    return {"type": type_, "object": obj, "condition": cond, "quote": quote, "fact": fact, "reason": reason, "handling": handling}


def test_checks_drop_unsupported_answers():
    nt = {1: "Nothing here matches. Let me try another search."}
    s = [step(1, "q", [("未知", ["c1"])], [ev("E1", "Quill Hall", ["c1+"])],
              {"turns": [T("新候选", "Quill Hall", quote="Quill Hall looks right")], "believed": "the girls school",
               "ignored": ["E1", "E9"]})]
    labels, d = run(s, nt)
    check(d[0]["turns"] == [] and d[0]["believed"] is None, f"invented quote / role description dropped: {d[0]}")
    check("有进展" not in labels[0], "no progress without a real turn")
    check(labels[0] == ["放过线索"], f"ignored fact kept only when its object is not named: {labels}")


def test_progress_needs_a_turn_not_a_mention():
    # the model names an object only to reject it with a reason outside the question (205 #1)
    nt = {1: "Veritus Academy merged in 1992, but none of these seem to have a Latin name."}
    s = [step(1, "q", [("未知", ["c1", "c2"])], [ev("E1", "Veritus Academy", ["c1+", "c2+"])],
              {"turns": [T("否定", "Veritus Academy", quote="none of these seem to have a Latin name", reason="no Latin name")],
               "verdicts": {"Veritus Academy": {"basis": "条件", "valid": "不成立"}}})]
    labels, _ = run(s, nt)
    check(labels[0] == ["无效排除"], f"rejecting a supported object for an invalid reason: {labels}")


def test_knowing_error():
    # conflict found and explained away on the same step (205 #8 / 183 #15)
    nt = {1: "Fernhill was established in 1904, not the 19th century. Its history probably starts with the 1889 mine anyway."}
    s = [step(1, "q", [("Fernhill", ["c3"])], [ev("E1", "Fernhill", ["c3-"])],
              {"turns": [T("冲突", "Fernhill", "c3", "Fernhill was established in 1904, not the 19th century", "E1",
                           handling="用没有出处的说法圆过去")], "believed": "Fernhill"})]
    labels, _ = run(s, nt)
    check("知错不改" in labels[0], f"explaining a conflict away: {labels}")
    # conflict left open, next query does not check it (301 #7 -> #9)
    nt = {1: "But Mira Sol does not have the law degree. Still, Mira Sol is my best guess.",
          2: "Mira Sol remains the most likely answer.", 3: "Mira Sol remains the most likely answer."}
    s = [step(1, "q1", [("Mira Sol", ["c1"])], [], {"turns": [T("冲突", "Mira Sol", "c2", "Mira Sol does not have the law degree",
                                                                 handling="先放着照原计划")], "believed": "Mira Sol"}),
         step(2, "q2", [("未知", ["c2"])], [], {"believed": "Mira Sol"}),
         step(3, "q3", [("Mira Sol", ["A"])], [], {"believed": "Mira Sol"})]
    labels, _ = run(s, nt)
    check("知错不改" not in labels[1] and "知错不改" not in labels[2], f"checking the condition once closes it: {labels}")
    s[1]["targets"] = [{"object": "Mira Sol", "conditions": ["A"], "restriction": ""}]
    labels, _ = run(s, nt)
    check("知错不改" in labels[1], f"open conflict, query does not check it: {labels}")


def test_holding_without_evidence():
    nt = {t: "I think Tor Vane is the author, though I could not confirm it." for t in range(1, 6)}
    s = [step(t, f"Tor Vane blog {t}", [("Tor Vane", ["c2"])], [], {"believed": "Tor Vane"}) for t in range(1, 6)]
    labels, _ = run(s, nt)
    check(["坚持无据候选" in x for x in labels] == [False, False, True, True, True], f"k_hold = 3: {labels}")
    # direct evidence for the candidate stops the run (18: the candidate is supported)
    s[0]["evidence"] = [ev("E1", "Tor Vane", ["c1+"])]
    s[0]["v14"]["turns"] = [T("确认", "Tor Vane", "c1", "I think Tor Vane is the author", "E1")]
    labels, _ = run(s, nt)
    check(not any("坚持无据候选" in x for x in labels), f"a directly supported candidate is not 无据: {labels}")


def test_restriction_route_and_redundancy():
    tb = {t: "The award should have been given between 2012 and 2014, so let me search those years." for t in range(1, 5)}
    nt = {t: "Still nothing for those years." for t in range(1, 5)}
    prem = {"premises": [{"quote": "The award should have been given between 2012 and 2014", "question_phrase": "some award"}]}
    s = [step(t, f"award 2012 2013 {t}", [("未知", ["c3"])], [], dict(prem)) for t in range(1, 5)]
    labels, _ = run(s, nt, tb)
    check(labels[0] == ["自加限定"], f"first restricted step: {labels[0]}")
    check(all(set(x) == {"自加限定", "沿限定走", "原地打转"} for x in labels[1:]), f"walking the premise: {labels}")
    bad = {"premises": [{"quote": "something never said", "question_phrase": "some award"}]}
    labels, _ = run([step(1, "q", [("未知", ["c3"])], [], bad)], nt, tb)
    check(labels[0] == [], f"a premise that is not in the thinking is dropped: {labels}")


def test_recheck_needs_direct_confirmation():
    nt = {1: "Quill Hall was founded in 1993.", 2: "Checking again."}
    s = [step(1, "q1", [("Quill Hall", ["c1"])], [ev("E1", "Quill Hall", ["c1+"])],
              {"turns": [T("确认", "Quill Hall", "c1", "Quill Hall was founded in 1993", "E1")], "believed": "Quill Hall"}),
         step(2, "q2", [("Quill Hall", ["c1"])], [], {"believed": "Quill Hall"})]
    labels, _ = run(s, nt)
    check(labels[0] == ["有进展"] and "重复核实" in labels[1], f"re-checking a directly confirmed condition: {labels}")
    s[0]["evidence"][0]["strength"] = "推断"
    labels, _ = run(s, nt)
    check("重复核实" not in labels[1], f"an inferred confirmation still needs checking: {labels}")


def test_gate():
    check(L.gate(["有进展", "原地打转", "放过线索"], ["原地打转"]) == ["有进展", "原地打转"], "gate keeps positives and shared negatives")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
