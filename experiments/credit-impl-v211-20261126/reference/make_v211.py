# -*- coding: utf-8 -*-
"""Build credit_v211.py from credit_v21.py with three exact, minimal replacements (v2.1.1)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "credit_v21.py"), encoding="utf-8").read()


def replace_once(text, old, new):
    assert text.count(old) == 1, old[:60]
    return text.replace(old, new)


# ---- header note
src = replace_once(src, '"""LedgerCredit v2.1 credit module (reference implementation of SPEC_v2.1.md).',
'''"""LedgerCredit v2.1.1 credit module (reference implementation of SPEC_v2.1.md + v2.1.1 patch).

v2.1.1 changes (only these three):
1. time axis = executed tool calls, not model turns: record t occupies exec_counts[t] slots of the
   H-slot budget in the progress area J (all counts 1 reproduces v2.1 exactly);
2. a trajectory with give-ups but no receivers is treated as zero capacity (default drop: give-ups -> 0);
3. a group in which any trajectory lacks a complete ledger falls back to outcome-only credit (preset A).

v2.1 notes:''')

# ---- 1. time axis on executed calls
old_tr = src[src.index("def trajectory_reward("):src.index("def token_shares(")]
new_tr = '''def trajectory_reward(records, derived, conds, outcome, waste_cost, params=PARAMS, exec_counts=None):
    """U = Y - beta_n*N + g*J - Y*min(W, w_max). J is the progress area over H execution slots:
    the slots used by record t's executed tool calls show the progress known before it (eta_p*p_{t-1});
    slots after the last execution show 1 for a correct submission, otherwise the last progress."""
    pr = params
    H, T = pr["H"], len(records)
    p = best_candidate_progress(derived, conds)
    phi = [0.0] * (H + 2)
    s, prev = 0, 0.0
    for t in range(1, T + 1):
        k = max(1, int((exec_counts or {}).get(t, 1)))
        for slot in range(s + 1, min(s + k, H) + 1):
            phi[slot] = pr["eta_p"] * prev
        s += k
        prev = p[t - 1] if t - 1 < len(p) else prev
    tail = 1.0 if outcome.get("Y") else pr["eta_p"] * prev
    for slot in range(min(s, H) + 1, H + 1):
        phi[slot] = tail
    if outcome.get("Y") and s >= H:
        phi[H] = 1.0                                     # answer after a full budget: last slot (as v2.1)
    J = sum(phi[1:H + 1]) / H
    Y = 1 if outcome.get("Y") else 0
    N = 0 if outcome.get("submitted") else 1
    Wt = min(waste_cost, pr["w_max"]) if Y else 0.0
    return Y - pr["beta_n"] * N + pr["g"] * J - Y * Wt, dict(J=J, W=Wt, executions=s)


'''
src = src.replace(old_tr, new_tr)

# ---- 2. no receiver -> zero capacity (routes into the existing infeasible branch)
src = replace_once(src, '''    if not recv or not give:
        log["mode"] = "no_receiver" if not recv else "nothing_to_move"
        return A, log
''', '''    if not give:
        log["mode"] = "nothing_to_move"
        return A, log
    if not recv:                                         # v2.1.1: zero capacity, handled as infeasible below
        log["no_receiver"] = True
''')

# ---- 3. incomplete ledger -> whole group falls back to outcome-only credit
old_g = src[src.index("def credit_for_group("):]
new_g = '''def ledger_complete(tr):
    """A trajectory's ledger is complete when it has one record (and derived row) per tool-call unit."""
    expected = tr.get("tool_units")
    if expected is None:
        expected = sum(1 for u in tr["tokens"] if u != "F")
    recs, der = tr.get("records") or [], tr.get("derived") or []
    return len(recs) == len(der) == expected and (expected == 0 or bool(tr.get("conds")))


def outcome_only_group(trajs, params=PARAMS):
    """Preset-A credit for a whole group: U = Y - beta_n*N, every unit keeps the LOO advantage."""
    U = [(1 if tr["outcome"].get("Y") else 0) - params["beta_n"] * (0 if tr["outcome"].get("submitted") else 1)
         for tr in trajs]
    out = []
    for tr, u, a in zip(trajs, U, loo_advantages(U)):
        has_final = tr["outcome"].get("submitted") or tr["tokens"].get("F", 0) > 0
        units = [x for x in tr["tokens"] if x != "F"] + (["F"] if has_final else [])
        role = {x: ("F" if x == "F" else "K") for x in units}
        out.append(dict(U=u, info=dict(J=0.0, W=0.0, executions=None), A_hat=a, A={x: a for x in units},
                        role=role, e={x: 0.0 for x in units}, P={}, R={}, diag={},
                        nu=token_shares(units, tr["tokens"]), log=dict(mode="ledger_fallback", ledger_fallback=True)))
    return out


def credit_for_group(trajs, params=PARAMS):
    if not all(ledger_complete(tr) for tr in trajs):
        return outcome_only_group(trajs, params)
    pre = []
    for tr in trajs:
        has_final = tr["outcome"].get("submitted") or tr["tokens"].get("F", 0) > 0
        units, P, R, D = extract_events(tr["records"], tr["derived"], tr["conds"], tr["outcome"], has_final,
                                        tr.get("costs"), tr.get("gold"), params)
        waste = sum(params["lam"] * (tr.get("costs") or {}).get(u, 1.0)
                    for u in units if any(t.startswith("浪费") for _, t in R.get(u, [])))
        U, info = trajectory_reward(tr["records"], tr["derived"], tr["conds"], tr["outcome"], waste, params,
                                    tr.get("exec_counts"))
        pre.append((units, P, R, D, U, info))
    A_hat = loo_advantages([x[4] for x in pre])
    out = []
    for tr, (units, P, R, D, U, info), a in zip(trajs, pre, A_hat):
        nu = token_shares(units, tr["tokens"])
        role, e = assign_roles(units, P, R, tr["outcome"].get("Y"), None, params)
        A, log = allocate(units, nu, a, role, e, params)
        out.append(dict(U=U, info=info, A_hat=a, A=A, role=role, e=e, P=dict(P), R=dict(R), diag=dict(D), nu=nu, log=log))
    return out
'''
src = src.replace(old_g, new_g)
open(os.path.join(HERE, "credit_v211.py"), "w", encoding="utf-8", newline="\n").write(src)
print("written credit_v211.py")
