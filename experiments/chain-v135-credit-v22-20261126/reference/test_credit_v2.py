# -*- coding: utf-8 -*-
"""Tests for credit_v2.py (SPEC §9). Run: python test_credit_v2.py
1. synthetic closed-form check (hand-computed toy numbers);
2. invariants on the 44 v13.4 chains (A0 normalized to ±1 per trajectory, single rollouts);
3. regression examples (853, 342, 18, 205);
4. trajectory reward ordering: every correct > every wrong > every no-submission;
5. agreement with the audit prototype (credit-audit-20261125/audit_transfer.py).
"""
import ast, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import credit_v2 as C

CODEX = "C:/Users/24413/.codex"
STATE = f"{CODEX}/chain-v134-scale-20261125/results_v134/STATE"
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


def lit(x):
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except Exception:
            return x
    return x


def req(call):
    it = call[0] if isinstance(call, list) else call
    return json.loads(it["attempts"][0]["receipt"]["request"]["messages"][1]["content"])


def tlen(v):
    v = lit(v)
    return sum(len(x.get("text", "")) if isinstance(x, dict) else len(str(x)) for x in v) if isinstance(v, list) else len(str(v or ""))


def load(q):
    rows = [json.loads(l) for l in open(f"{STATE}/{q}__rep1/a.jsonl", encoding="utf-8")]
    recs = [r["record"] for r in rows]
    der = [{k: lit(v) for k, v in r["derived"].items()} for r in rows]
    conds = [c["id"] for c in lit(req(rows[0]["calls"]["Q1"])["条件清单"])]
    tokens = {t: tlen(req(r["calls"]["Q1"])["调用前思考"]) + tlen(req(r["calls"]["Q1"])["本次查询"]) for t, r in enumerate(rows, 1)}
    last = req(rows[-1]["calls"]["Q3"])
    tokens["F"] = tlen(last.get("下一轮思考")) + tlen(last.get("正式答案"))
    return recs, der, conds, tokens


def groups():
    sel = json.load(open(f"{CODEX}/chain-extract-v7-20261124/SELECTION.json", encoding="utf-8"))
    g = {q: v["group"] for q, v in sel["traces"].items()}
    for r in json.load(open(f"{CODEX}/chain-v13-scale-20261125/SELECTION_v13.json", encoding="utf-8"))["selected"]:
        g[r["query_id"]] = r["group"]
    gold = {q: v[0] for q, v in json.load(open(f"{CODEX}/chain-reader-v81-20261124/grading_all.internal.json", encoding="utf-8"))["gold"].items()}
    gold.update({q: v["gold"][0] for q, v in json.load(open(f"{CODEX}/chain-v113-holdout-20261124/grading_v113.internal.json", encoding="utf-8")).items()})
    gold.update(json.load(open(f"{CODEX}/chain-v13-scale-20261125/GOLD_NEW.json", encoding="utf-8"))["gold"])
    return g, gold


def run_one(q, grp, gold, params=C.PARAMS):
    recs, der, conds, tokens = load(q)
    outcome = {"Y": grp == "C", "submitted": grp in ("C", "W")}
    has_final = outcome["submitted"] or tokens.get("F", 0) > 0
    units, P, R = C.extract_events(recs, der, conds, outcome, has_final, None, gold, params)
    role, pi, r = C.assign_roles(units, P, R, None, params)
    nu = C.token_shares(units, tokens)
    A0 = 1.0 if grp == "C" else -1.0
    A, log = C.transfer(units, nu, A0, role, pi, r, params)
    waste = sum(params["lam"] for u in units if any(t.startswith("浪费") for _, t in R.get(u, [])))
    U, info = C.trajectory_reward(recs, der, conds, outcome, waste, params)
    return dict(units=units, P=P, R=R, role=role, nu=nu, A0=A0, A=A, log=log, U=U, info=info)


def test_synthetic():
    p = dict(C.PARAMS, xi_neg=0.0, cap=1.0)
    units = [1, 2, 3, 4, "F"]
    nu = {u: 0.2 for u in units}
    role = {1: "C", 2: "C", 3: "R", 4: "C", "F": "C"}
    pi = {1: 0.1875, 2: 0.25, 3: 0.0, 4: 0.0625, "F": 0.5}
    r = {1: 0, 2: 0, 3: 0.08125, 4: 0, "F": 0}
    A, _ = C.transfer(units, nu, 1.038, role, pi, r, p)
    exp = {1: 1.2326, 2: 1.2975, 3: 0.0, 4: 1.1029, "F": 1.557}
    check(all(abs(A[u] - exp[u]) < 1e-3 for u in units), f"synthetic success {A}")
    units = [1, 2, 3, 4]
    nu = {u: 0.25 for u in units}
    role = {1: "C", 2: "R", 3: "R", 4: "R"}
    A, _ = C.transfer(units, nu, -0.421, role, {1: 0.1875, 2: 0, 3: 0, 4: 0}, {1: 0, 2: 0.28125, 3: 0.05, 4: 0.05}, p)
    exp = {1: 0.0, 2: -0.7316, 3: -0.4762, 4: -0.4762}
    check(all(abs(A[u] - exp[u]) < 1e-3 for u in units), f"synthetic failure {A}")
    check(abs(sum(C.loo_advantages([1, 0, 0, 0]))) < 1e-12, "LOO advantages sum to zero for equal-size groups")


def test_invariants(res):
    for q, x in res.items():
        mean = sum(x["nu"][u] * x["A"][u] for u in x["units"])
        check(abs(mean - x["A0"]) <= x["log"]["dropped"] + 1e-6, f"{q} conservation: mean {mean:.4f} A0 {x['A0']} dropped {x['log']['dropped']:.4f}")
        for u in x["units"]:
            if x["role"][u] == "C":
                check(x["A"][u] >= -1e-9, f"{q} unit {u}: contributor negative {x['A'][u]:.3f}")
            if x["role"][u] == "R" and not x["log"]["no_contributor"]:
                check(x["A"][u] <= 1e-9, f"{q} unit {u}: responsible positive {x['A'][u]:.3f}")
            if x["role"][u] == "K":
                check(abs(x["A"][u] - x["A0"]) < 1e-9, f"{q} unit {u}: unknown unit changed")
            check(abs(x["A"][u] - x["A0"]) <= 2 * C.PARAMS["cap"] + 2.5, f"{q} unit {u}: change too large {x['A'][u]:.3f}")


def test_examples(res):
    worst = lambda q: min(res[q]["units"], key=lambda u: res[q]["A"][u])
    best = lambda q: max(res[q]["units"], key=lambda u: res[q]["A"][u])
    check(worst("853") == 7, f"853: excluding the correct answer should carry the most blame, got unit {worst('853')}")
    check(res["853"]["A"][4] == 0.0, "853: the unit that surfaced the correct answer should carry no blame")
    check(worst("342") == 2, f"342: ignoring the correct answer in the returns should carry the most blame, got {worst('342')}")
    check(res["342"]["A"][1] == 0.0, "342: the unit that surfaced the correct answer should carry no blame")
    check(worst("18") == 3, f"18: the first stage that should have answered should carry the most blame, got {worst('18')}")
    check(best("205") in (1, "F"), f"205: the key retrieval or the correct submission should get the most credit, got {best('205')}")
    check(all(res["205"]["A"][u] == 0.0 for u in (3, 4)), "205: the spinning units should stop being reinforced")


def test_reward_order(res, grp):
    U = {g: [res[q]["U"] for q in res if grp[q] == g] for g in ("C", "W", "N")}
    check(min(U["C"]) > max(U["W"]) and min(U["W"]) > max(U["N"]), f"reward order: C {min(U['C']):.3f}..{max(U['C']):.3f}, "
          f"W {min(U['W']):.3f}..{max(U['W']):.3f}, N {min(U['N']):.3f}..{max(U['N']):.3f}")
    return {g: (round(min(v), 3), round(max(v), 3)) for g, v in U.items()}


def test_prototype(res, grp):
    sys.path.insert(0, f"{CODEX}/credit-audit-20261125")
    import audit_transfer as AT
    o = {"net_roles": True, "strict_gold": True, "hindsight_waste": True, "xi": 0.5, "xi_pos": 0.0,
         "drop_excess": True, "completion_small": True, "exposure": True}
    diffs = []
    for q in res:
        d = AT.load_judge(q, "a")
        r = AT.audit_traj(q, *d[:6], False, opts=o)
        diffs += [abs(r["A"][u] - res[q]["A"][u]) for u in r["units"] if u in res[q]["A"]]
    big = sum(x > 0.05 for x in diffs)
    print(f"prototype agreement: {len(diffs)} units, max |diff| {max(diffs):.3f}, units differing by >0.05: {big}")
    check(big <= 0.05 * len(diffs), "reference implementation should match the audit prototype on >=95% of units")


if __name__ == "__main__":
    grp, gold = groups()
    ids = sorted([d.split("__")[0] for d in os.listdir(STATE)], key=int)
    res = {q: run_one(q, grp[q], gold.get(q)) for q in ids}
    test_synthetic()
    test_invariants(res)
    test_examples(res)
    ranges = test_reward_order(res, grp)
    test_prototype(res, grp)
    roles = {}
    for x in res.values():
        for v in x["role"].values():
            roles[v] = roles.get(v, 0) + 1
    print("U ranges:", ranges)
    print("role counts:", roles, " capped:", sum(x["log"]["capped"] for x in res.values()),
          " dropped mass (mean per trajectory):", round(sum(x["log"]["dropped"] for x in res.values()) / len(res), 4))
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
