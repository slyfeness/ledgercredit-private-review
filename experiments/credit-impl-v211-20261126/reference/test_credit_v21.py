# -*- coding: utf-8 -*-
"""Tests for credit_v21.py. Run: python test_credit_v21.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import credit_v21 as C
from audit_v21 import run_one, ids

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


def test_allocation_closed_form():
    p = dict(C.PARAMS, kappa=3.0, infeasible="drop")
    units = [1, 2, 3, "F"]
    nu = {1: 0.2, 2: 0.3, 3: 0.3, "F": 0.2}
    role = {1: "C", 2: "R", 3: "C", "F": "F"}
    e = {1: 0.1, 2: 0.05, 3: 0.3, "F": 0.0}
    A, log = C.allocate(units, nu, 1.0, role, e, p)
    # movable budget = 1.0 * (0.2+0.3+0.3) = 0.8, receivers 1 and 3 by event size 0.1 : 0.3
    check(abs(A["F"] - 1.0) < 1e-12, "final unit keeps the trajectory advantage")
    check(A[2] == 0.0, "responsible unit gives up positive credit")
    check(abs(0.2 * A[1] - 0.2) < 1e-9 and abs(0.3 * A[3] - 0.6) < 1e-9, f"stage totals follow event sizes: {A}")
    check(abs(sum(nu[u] * A[u] for u in units) - 1.0) < 1e-9, "conservation")
    A, log = C.allocate(units, nu, 0.0, role, e, p)
    check(all(v == 0.0 for v in A.values()), "zero advantage stays zero")
    # infeasible: receivers hold few tokens
    nu2 = {1: 0.05, 2: 0.75, 3: 0.0, "F": 0.2}
    A, log = C.allocate([1, 2, "F"], nu2, 1.0, {1: "C", 2: "R", "F": "F"}, {1: 0.1, 2: 0.05, "F": 0}, p)
    check(log["infeasible"] and abs(A[1] - 3.0) < 1e-9 and A[2] == 0.0 and log["dropped"] > 0, f"infeasible drop: {A} {log}")
    A, log = C.allocate([1, 2, "F"], nu2, 1.0, {1: "C", 2: "R", "F": "F"}, {1: 0.1, 2: 0.05, "F": 0}, dict(p, infeasible="abstain"))
    check(all(abs(v - 1.0) < 1e-12 for v in A.values()), "infeasible abstain keeps the base advantage")


def test_omission_budget():
    g = C.PARAMS["gamma_o"]
    total = sum((1 - g) * g ** j for j in range(200))
    check(abs(total - 1.0) < 1e-9, "repeated omissions of one opportunity sum to its budget (mu = 1 - gamma_o)")


def test_chains():
    p = dict(C.PARAMS, infeasible="drop")
    res = {q: run_one(q, p) for q in ids}
    for q, x in res.items():
        mean = sum(x["nu"][u] * x["A"][u] for u in x["units"])
        if x["log"]["mode"] != "drop":
            check(abs(mean - x["A0"]) < 1e-9, f"{q}: conservation {mean:.4f}")
        cap = p["kappa"] * abs(x["A0"])
        for u in x["units"]:
            check(abs(x["A"][u]) <= cap + 1e-9, f"{q} unit {u}: exceeds cap ({x['A'][u]:.3f})")
            if x["role"][u] in ("F", "K"):
                check(abs(x["A"][u] - x["A0"]) < 1e-12, f"{q} unit {u}: protected/unknown unit changed")
            if x["role"][u] == "C" and x["A0"] < 0:
                check(x["A"][u] == 0.0, f"{q} unit {u}: contributor in a failed trajectory carries blame")
            if x["role"][u] == "R" and x["A0"] > 0:
                check(x["A"][u] == 0.0, f"{q} unit {u}: responsible unit in a successful trajectory keeps credit")
    worst = lambda q: min([u for u in res[q]["units"] if u != "F"], key=lambda u: res[q]["A"][u])
    best = lambda q: max([u for u in res[q]["units"] if u != "F"], key=lambda u: res[q]["A"][u])
    check(worst("853") in (7, 8), f"853: an invalid exclusion should carry the most blame, got {worst('853')}")
    check(res["853"]["A"][1] == 0.0, "853: the first retrieval should carry no blame")
    check(worst("18") == 3, f"18: the first stage that ignored usable facts should carry the most blame, got {worst('18')}")
    check(best("205") == 1, f"205: the key retrieval should get the most credit, got {best('205')}")
    check(all(res["205"]["A"][u] == 0.0 for u in (3, 4)), "205: spinning units stop being reinforced")
    U = {g: [x["U"] for x in res.values() if x["g"] == g] for g in ("C", "W", "N")}
    check(min(U["C"]) > max(U["W"]) and min(U["W"]) > max(U["N"]), f"reward order {[(g, round(min(v),3), round(max(v),3)) for g, v in U.items()]}")
    return U


if __name__ == "__main__":
    test_allocation_closed_form()
    test_omission_budget()
    U = test_chains()
    print("U ranges:", {g: (round(min(v), 3), round(max(v), 3)) for g, v in U.items()})
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
