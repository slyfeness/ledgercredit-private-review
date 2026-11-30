# -*- coding: utf-8 -*-
"""Dump exact per-unit outputs of the reference credit_v211 (v2.1.1) on the 44 v13.4 chains (parity target).
Configs: default / abstain / partial / privileged, per trajectory with A_hat fixed to +1/-1 (as audit_v21),
plus credit_for_group on pseudo-groups (ids sorted as ints, chunks of 8; real LOO, char-length token proxy, costs=None)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import credit_v211 as C
import test_credit_v2 as TT

grp, gold = TT.groups()
EXEC = {q: {int(k): v for k, v in d.items()} for q, d in json.load(open("EXEC_COUNTS.internal.json", encoding="utf-8"))["exec_counts"].items()}
ids = sorted([d.split('__')[0] for d in os.listdir(TT.STATE)], key=int)
DATA = {q: TT.load(q) for q in ids}
key = lambda u: str(u)


def per_traj(params):
    out = {}
    for q in ids:
        recs, der, conds, tokens = DATA[q]
        g = grp[q]
        outcome = {"Y": g == "C", "submitted": g in ("C", "W")}
        has_final = outcome["submitted"] or tokens.get("F", 0) > 0
        units, P, R, D = C.extract_events(recs, der, conds, outcome, has_final, None, gold.get(q), params)
        nu = C.token_shares(units, tokens)
        role, e = C.assign_roles(units, P, R, outcome["Y"], None, params)
        a = 1.0 if g == "C" else -1.0
        A, log = C.allocate(units, nu, a, role, e, params)
        waste = sum(params["lam"] for u in units if any(t.startswith("浪费") for _, t in R.get(u, [])))
        U, info = C.trajectory_reward(recs, der, conds, outcome, waste, params, EXEC[q])
        out[q] = dict(group=g, units=[key(u) for u in units], nu={key(u): nu[u] for u in units},
                      P={key(u): P.get(u, []) for u in units}, R={key(u): R.get(u, []) for u in units},
                      DIAG={key(u): D.get(u, []) for u in units}, role={key(u): role[u] for u in units},
                      e={key(u): e[u] for u in units}, A_hat=a, A={key(u): A[u] for u in units}, log=log, U=U, info=info)
    return out


def pseudo_groups(params):
    out = []
    for i in range(0, len(ids), 8):
        chunk = ids[i:i + 8]
        trajs = []
        for q in chunk:
            recs, der, conds, tokens = DATA[q]
            g = grp[q]
            trajs.append(dict(records=recs, derived=der, conds=conds, tokens=tokens,
                              outcome={"Y": g == "C", "submitted": g in ("C", "W")}, costs=None, gold=gold.get(q),
                              exec_counts=EXEC[q]))
        res = C.credit_for_group(trajs, params)
        out.append(dict(ids=chunk, results=[dict(U=r["U"], info=r["info"], A_hat=r["A_hat"],
                                                  A={key(u): v for u, v in r["A"].items()},
                                                  role={key(u): v for u, v in r["role"].items()},
                                                  e={key(u): v for u, v in r["e"].items()}, log=r["log"]) for r in res]))
    return out


base = dict(C.PARAMS)
dump = dict(
    note="reference credit_v21 outputs; floats are exact (json repr); unit keys are strings ('F' = final unit)",
    ids=ids,
    per_trajectory={
        "default": per_traj(base),
        "abstain": per_traj(dict(base, infeasible="abstain")),
        "partial": per_traj(dict(base, infeasible="partial")),
        "privileged": per_traj(dict(base, privileged=True)),
    },
    pseudo_groups={"default": pseudo_groups(base), "privileged": pseudo_groups(dict(base, privileged=True))},
)
json.dump(dump, open("BASELINE_units_v211.internal.json", "w", encoding="utf-8"), ensure_ascii=False)
n = sum(len(v["units"]) for v in dump["per_trajectory"]["default"].values())
print("trajectories", len(ids), "units", n, "pseudo-groups", len(dump["pseudo_groups"]["default"]))
