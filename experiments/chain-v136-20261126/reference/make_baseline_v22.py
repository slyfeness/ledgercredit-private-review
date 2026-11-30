# -*- coding: utf-8 -*-
"""Exact parity target for v13.5 ledger + v2.2 credit on the 44 v13.4 chains (both passes). PRIVATE output.
ledger: ledger_v135.run per (trajectory, pass) -> derived steps (labels, route, view, chain, tier, diagnostic).
credit: per trajectory with A_hat fixed to +1/-1 (pass a, negative events gated by pass b), default and
privileged; plus credit_for_group on pseudo-groups (ids sorted as ints, chunks of 8, records_b supplied)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ledger_v135 as L5
import credit_v22 as C
import data_v135 as DV
import test_credit_v2 as TT

allc, grp, gold = DV.load_all()
ids = DV.ids()
EXEC = {q: {int(k): v for k, v in d.items()} for q, d in
        json.load(open(os.path.join(HERE, "EXEC_COUNTS.internal.json"), encoding="utf-8"))["exec_counts"].items()}
key = lambda u: str(u)
led = {k: L5.run(x["record"], x["returns_text"], x["gold"], x["t_belief"], x["question"], x["next_text"]) for k, x in allc.items()}
tokens = {q: TT.load(q)[3] for q in ids}


def traj(q):
    a, b = led[(q, "a")], led[(q, "b")]
    g = grp[q]
    return dict(records=a["record"]["steps"], derived=a["steps"], records_b=b["record"]["steps"], derived_b=b["steps"],
                conds=allc[(q, "a")]["record"]["conditions"], tokens=tokens[q],
                outcome={"Y": g == "C", "submitted": g in ("C", "W")}, costs=None, gold=gold.get(q), exec_counts=EXEC[q])


def per_traj(params):
    out = {}
    for q in ids:
        tr = traj(q)
        o = tr["outcome"]
        hf = o["submitted"] or tr["tokens"].get("F", 0) > 0
        units, P, R, D = C.extract_events(tr["records"], tr["derived"], tr["conds"], o, hf, None, tr["gold"], params)
        _, _, Rb, _ = C.extract_events(tr["records_b"], tr["derived_b"], tr["conds"], o, hf, None, tr["gold"], params)
        R = C.gate_two_pass(R, Rb)
        nu = C.token_shares(units, tr["tokens"])
        role, e = C.assign_roles(units, P, R, o["Y"], None, params)
        a = 1.0 if o["Y"] else -1.0
        A, log = C.allocate(units, nu, a, role, e, params)
        waste = sum(params["lam"] for u in units if any(t.startswith("浪费") for _, t in R.get(u, [])))
        U, info = C.trajectory_reward(tr["records"], tr["derived"], tr["conds"], o, waste, params, EXEC[q])
        out[q] = dict(group=grp[q], units=[key(u) for u in units], nu={key(u): nu[u] for u in units},
                      P={key(u): P.get(u, []) for u in units}, R={key(u): R.get(u, []) for u in units},
                      DIAG={key(u): D.get(u, []) for u in units}, role={key(u): role[u] for u in units},
                      e={key(u): e[u] for u in units}, A_hat=a, A={key(u): A[u] for u in units}, log=log, U=U, info=info)
    return out


def pseudo_groups(params):
    out = []
    for i in range(0, len(ids), 8):
        chunk = ids[i:i + 8]
        res = C.credit_for_group([traj(q) for q in chunk], params)
        out.append(dict(ids=chunk, results=[dict(U=r["U"], info=r["info"], A_hat=r["A_hat"],
                                                  A={key(u): v for u, v in r["A"].items()},
                                                  role={key(u): v for u, v in r["role"].items()},
                                                  e={key(u): v for u, v in r["e"].items()}, log=r["log"]) for r in res]))
    return out


base = dict(C.PARAMS)
dump = dict(
    note="reference ledger_v135 + credit_v22 outputs; floats exact; unit keys are strings ('F' = final unit)",
    ids=ids,
    ledger={f"{q}/{v}": dict(steps=led[(q, v)]["steps"],
                             uptake=[dict(step=s["step"], verdicts=s["verdicts"], earlier_adopted=s["earlier_adopted"])
                                     for s in led[(q, v)]["record"]["steps"]]) for (q, v) in led},
    per_trajectory={"default": per_traj(base), "privileged": per_traj(dict(base, privileged=True))},
    pseudo_groups={"default": pseudo_groups(base)},
)
json.dump(dump, open(os.path.join(HERE, "BASELINE_units_v2251.internal.json"), "w", encoding="utf-8"), ensure_ascii=False)
d = dump["per_trajectory"]["default"]
roles = {}
for q in ids:
    for r in d[q]["role"].values():
        roles[r] = roles.get(r, 0) + 1
route_units = sum(1 for q in ids for v in d[q]["R"].values() for _, t in v if t.startswith("错误路线"))
print("trajectories", len(ids), "units", sum(len(d[q]["units"]) for q in ids), "roles", roles, "route-error units", route_units)
