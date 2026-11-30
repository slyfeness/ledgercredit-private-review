# -*- coding: utf-8 -*-
"""Tests for credit_v211.py (v2.1.1 patch). Run: PYTHONIOENCODING=utf-8 python test_credit_v211.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import credit_v21 as V21
import credit_v211 as C
import test_credit_v2 as TT

FAILS = []
def check(cond, msg):
    if not cond:
        FAILS.append(msg); print("FAIL:", msg)

grp, gold = TT.groups()
ids = sorted([d.split('__')[0] for d in os.listdir(TT.STATE)], key=int)
DATA = {q: TT.load(q) for q in ids}
EXEC = {q: {int(k): v for k, v in d.items()} for q, d in
        json.load(open(os.path.join(HERE, "EXEC_COUNTS.internal.json"), encoding="utf-8"))["exec_counts"].items()}
outc = lambda q: {"Y": grp[q] == "C", "submitted": grp[q] in ("C", "W")}


def run(q, mod, params, exec_counts=None):
    recs, der, conds, tokens = DATA[q]
    o = outc(q)
    has_final = o["submitted"] or tokens.get("F", 0) > 0
    units, P, R, D = mod.extract_events(recs, der, conds, o, has_final, None, gold.get(q), params)
    nu = mod.token_shares(units, tokens)
    role, e = mod.assign_roles(units, P, R, o["Y"], None, params)
    a = 1.0 if grp[q] == "C" else -1.0
    A, log = mod.allocate(units, nu, a, role, e, params)
    waste = sum(params["lam"] for u in units if any(t.startswith("浪费") for _, t in R.get(u, [])))
    if mod is C:
        U, info = mod.trajectory_reward(recs, der, conds, o, waste, params, exec_counts)
    else:
        U, info = mod.trajectory_reward(recs, der, conds, o, waste, params)
    return dict(units=units, role=role, A=A, A0=a, log=log, U=U, info=info, nu=nu, R=R)


def test_backward_compatible():
    for cfg in ({}, {"infeasible": "abstain"}, {"infeasible": "partial"}, {"privileged": True}):
        p = dict(C.PARAMS, **cfg)
        for q in ids:
            new, old = run(q, C, p), run(q, V21, p)
            check(new["A"] == old["A"] and new["role"] == old["role"], f"{q} {cfg}: allocation changed")
            check(new["U"] == old["U"], f"{q} {cfg}: U changed with all counts = 1")


def test_execution_axis():
    p = dict(C.PARAMS)
    changed, parallel = set(), {q for q in ids if any(k > 1 for k in EXEC[q].values())}
    U = {g: [] for g in "CWN"}
    for q in ids:
        new, old = run(q, C, p, EXEC[q]), run(q, V21, p)
        if new["U"] != old["U"]:
            changed.add(q)
        check(new["info"]["executions"] == sum(EXEC[q].values()), f"{q}: execution count")
        U[grp[q]].append(new["U"])
    check(changed <= parallel, f"single-call trajectories changed: {sorted(changed - parallel)}")
    check(min(U["C"]) > max(U["W"]) and min(U["W"]) > max(U["N"]), "reward order correct > wrong > no-submit")
    # synthetic: same progress profile; A = 7 records x 3 calls (20 executions), B = 14 records x 1 call
    conds = ["c1", "A"]
    def chain(T):
        return [{"query": "q", "targets": [], "evidence": []} for _ in range(T)], \
               [{"view": {}, "chain": {}, "excluded_now": []} for _ in range(T)]
    rA, dA = chain(7); rB, dB = chain(14)
    o = {"Y": True, "submitted": True}
    kA = {t: 3 for t in range(1, 7)}; kA[7] = 2
    uA = C.trajectory_reward(rA, dA, conds, o, 0.0, p, kA)[0]
    uB = C.trajectory_reward(rB, dB, conds, o, 0.0, p, None)[0]
    check(uB > uA, f"fewer executions must earn more progress area: A={uA:.3f} B={uB:.3f}")
    print(f"   parallel trajectories {len(parallel)}, U changed {len(changed)}; synthetic A(20 calls)={uA:.3f} < B(14 calls)={uB:.3f}")
    return U


def test_no_receiver():
    p = dict(C.PARAMS)
    units, nu = [1, 2, 3, "F"], {1: 0.3, 2: 0.3, 3: 0.2, "F": 0.2}
    # failed trajectory: contributors only, no responsible unit
    role, e = {1: "C", 2: "C", 3: "K", "F": "F"}, {1: 0.1, 2: 0.2, 3: 0.0, "F": 0.0}
    A, log = C.allocate(units, nu, -1.0, role, e, p)
    check(A[1] == 0.0 and A[2] == 0.0 and A[3] == -1.0 and A["F"] == -1.0, f"failed, no receiver: {A}")
    check(log["no_receiver"] and log["mode"] == "drop" and abs(log["dropped"] - 0.6) < 1e-12, f"log {log}")
    A, _ = C.allocate(units, nu, -1.0, role, e, dict(p, infeasible="abstain"))
    check(all(v == -1.0 for v in A.values()), "abstain keeps the base advantage")
    A, _ = C.allocate(units, nu, -1.0, role, e, dict(p, infeasible="partial"))
    check(all(abs(v + 1.0) < 1e-12 for v in A.values()), "partial keeps the base advantage")
    # successful trajectory: responsible units only
    role, e = {1: "R", 2: "R", 3: "K", "F": "F"}, {1: 0.05, 2: 0.05, 3: 0.0, "F": 0.0}
    A, log = C.allocate(units, nu, 1.0, role, e, p)
    check(A[1] == 0.0 and A[2] == 0.0 and A["F"] == 1.0, f"success, no receiver: {A}")
    # nothing to move is unchanged
    role, e = {1: "C", 2: "K", 3: "K", "F": "F"}, {1: 0.1, 2: 0.0, 3: 0.0, "F": 0.0}
    A, log = C.allocate(units, nu, 1.0, role, e, p)
    check(all(v == 1.0 for v in A.values()) and log["mode"] == "nothing_to_move", "nothing to move")


def test_ledger_fallback():
    p = dict(C.PARAMS)
    chunk = ids[:8]
    def trajs(blank=None):
        out = []
        for q in chunk:
            recs, der, conds, tokens = DATA[q]
            out.append(dict(records=[] if q == blank else recs, derived=[] if q == blank else der, conds=conds,
                            tokens=tokens, outcome=outc(q), costs=None, gold=gold.get(q), exec_counts=EXEC[q]))
        return out
    full = C.credit_for_group(trajs(), p)
    check(not any(r["log"].get("ledger_fallback") for r in full), "complete group must not fall back")
    fb = C.credit_for_group(trajs(blank=chunk[3]), p)
    U = [(1 if outc(q)["Y"] else 0) - 0.2 * (0 if outc(q)["submitted"] else 1) for q in chunk]
    check(all(r["log"].get("ledger_fallback") for r in fb), "incomplete group falls back as a whole")
    check(all(abs(r["U"] - u) < 1e-12 for r, u in zip(fb, U)), "fallback utility is Y - beta_n*N")
    check(all(all(v == r["A_hat"] for v in r["A"].values()) for r in fb), "fallback keeps A = A_hat everywhere")
    # a trajectory without tool calls and without records is complete
    check(C.ledger_complete(dict(records=[], derived=[], conds=[], tokens={"F": 10})), "zero-tool trajectory complete")


def test_invariants():
    p = dict(C.PARAMS)
    for q in ids:
        x = run(q, C, p, EXEC[q])
        cap = p["kappa"] * abs(x["A0"])
        for u in x["units"]:
            check(abs(x["A"][u]) <= cap + 1e-9, f"{q} {u}: cap")
            if x["role"][u] in ("F", "K"):
                check(x["A"][u] == x["A0"], f"{q} {u}: F/K changed")
            if x["role"][u] == "C" and x["A0"] < 0:
                check(x["A"][u] == 0.0, f"{q} {u}: contributor carries blame")
            if x["role"][u] == "R" and x["A0"] > 0:
                check(x["A"][u] == 0.0, f"{q} {u}: responsible unit keeps credit")


if __name__ == "__main__":
    test_backward_compatible()
    U = test_execution_axis()
    test_no_receiver()
    test_ledger_fallback()
    test_invariants()
    print("U ranges:", {g: (round(min(v), 3), round(max(v), 3)) for g, v in U.items()})
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
