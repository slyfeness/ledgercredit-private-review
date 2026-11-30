# -*- coding: utf-8 -*-
"""LedgerCredit v2 credit module: reference implementation of SPEC.md (replaces v1 M4–M7).

Generic code, no dataset content. Inputs per trajectory:
  records  : ledger records, one per tool stage t = 1..T (schema of ledger_v134.py)
  derived  : ledger_v134.run(...)["steps"], aligned with records
  conds    : condition ids, including "A" (the asked item)
  outcome  : {"Y": 1 if the submitted answer is correct else 0, "submitted": bool}
  tokens   : {unit: generated tokens that enter the policy loss}   unit = 1..T or "F"
  costs    : {unit: normalized resource cost}  (generated + returned tokens) / C_REF; default 1.0
  confident: {step t: bool}  optional; two-run agreement of record t
  gold     : gold answer string, optional (only used for "excluded the correct answer")

Index rule (SPEC §2): record t's targets, query and returned evidence belong to unit t;
record t's processing (verdicts, earlier adoptions, exclusions, answer chain, assertions) was read
from the NEXT think, so it belongs to unit t+1, or to the final unit F for the last record.
"""
from collections import defaultdict

from ledger_v134 import canon, same

PARAMS = dict(
    H=20,            # budget in model turns
    beta_n=0.2,      # no-submission penalty
    g=0.3,           # weight of the progress area J
    eta_p=0.5,       # progress before a correct submission is at most eta_p
    w_max=0.2,       # cap on the waste charge inside U (correct trajectories only)
    lam=0.05,        # waste size per unit of normalized cost
    rho_r=0.5,       # share of a resolution credited to the retrieving unit
    psi=1.0,         # error size multiplier
    mu=0.5,          # omission size multiplier
    gamma_o=0.5,     # decay of repeated omissions (consecutive stages)
    eps_x=0.25,      # small events (valid exclusion, readmission, invalid exclusion) as a fraction of w_A
    xi_neg=0.5,      # re-split of negative mass inside the responsible set by responsibility size
    xi_pos=0.0,      # same for positive mass inside the contributor set (0 = off)
    cap=1.0,         # max per-token change of a unit's advantage
    gate_low_conf=False,  # treat low-confidence units as "unknown" (no transfer in or out)
    readmission=False,    # P4: credit for re-admitting an excluded object (off: noisy in current chains)
)
WASTE_LABELS = {"重复核实", "原地打转", "严格重复", "查没问的", "追已排除"}
WASTE_POSITIONS = {"已够还查", "信念后核实"}


def condition_weights(conds):
    rest = [c for c in conds if c != "A"]
    return {c: (0.5 if c == "A" else 0.5 / max(1, len(rest))) for c in conds}


def _status(v):
    return v[0] if isinstance(v, (list, tuple)) else v


def _direct(v):
    return bool(v[2]) if isinstance(v, (list, tuple)) and len(v) > 2 else False


def extract_events(records, derived, conds, outcome, has_final, costs=None, gold=None, params=PARAMS):
    """Return units, P, R: P/R map unit -> list of (size, tag). SPEC §4."""
    pr = params
    T = len(records)
    units = list(range(1, T + 1)) + (["F"] if has_final else [])
    proc = lambda t: (t + 1) if t < T else ("F" if has_final else T)
    costs = costs or {}
    w = condition_weights(conds)
    wA, wmin = w.get("A", 0.5), min(w.values())
    sig = lambda ev: 1.0 if ev.get("strength") == "直接" else 0.5
    P, R = defaultdict(list), defaultdict(list)
    known, registry, slots, adopted, pursued = [], {}, {}, set(), set()
    run_conflict = run_ready = 0
    for t, (rec, d) in enumerate(zip(records, derived), start=1):
        up = proc(t)
        for ev in rec.get("evidence", []):
            e = dict(ev, about=canon(ev.get("about"), known), step=t)
            registry[e["key"]] = e
        # P1 resolution: adoption at record t (uptake -> unit up, retrieval share -> origin unit)
        keys = [k for k, v in (rec.get("verdicts") or {}).items()
                if (v.get("verdict") if isinstance(v, dict) else v) == "采纳"]
        late = set(rec.get("earlier_adopted", []))
        keys += [k for k in rec.get("earlier_adopted", []) if k not in keys]
        for k in keys:
            if k in adopted or k not in registry:
                continue
            adopted.add(k)
            ev = registry[k]
            for cc in ev.get("conditions", []):
                slot = (ev["about"], cc["id"])
                st = "✘" if cc.get("effect") == "冲突" else "✔"
                if slots.get(slot) is None or (st == "✘" and slots[slot] != "✘"):
                    slots[slot] = st
                    m = pr["eta_p"] * w.get(cc["id"], wmin) * sig(ev)
                    P[up].append(((1 - pr["rho_r"]) * m, f"采纳{k}{'(迟)' if k in late else ''}"))
                    P[ev["step"]].append((pr["rho_r"] * m, f"取到{k}"))
        # exclusions
        mg = d.get("missed_gold") or []
        for ex in d.get("excluded_now") or []:
            obj = ex.get("object")
            bad = ex.get("basis") in ("题外", "无依据") or ex.get("valid") == "不成立"
            had_clue = any(same(e["about"], obj) and any(c.get("effect") == "支持" for c in e.get("conditions", []))
                           for e in registry.values())
            if gold and same(obj, gold):                                           # E1
                R[up].append((pr["psi"] * pr["eta_p"] * wA, f"排除正确答案{obj}"))
            elif bad and had_clue:                                                # E2
                R[up].append((pr["psi"] * pr["eta_p"] * wA * pr["eps_x"], f"无效排除{obj}"))
            elif ex.get("basis") == "条件" and ex.get("valid") == "成立" and canon(obj, known) in pursued:   # P3
                P[up].append((pr["eta_p"] * wA * pr["eps_x"], f"有效排除{obj}"))
        # P4 readmission (a correction that is not an earlier adoption)
        labels = set(d.get("labels") or [])
        if pr.get("readmission") and "改正" in labels and not rec.get("earlier_adopted"):
            P[up].append((pr["eta_p"] * wA * pr["eps_x"], "重新纳入"))
        # O1 ignored useful evidence (+ P2 exposure credit to the retrieving unit)
        gold_keys = {x for x in mg if isinstance(x, str) and x.startswith("E")}
        missed = list(d.get("missed") or [])
        for k in missed + [k for k in (d.get("unused") or []) if k not in missed]:
            ev = registry.get(k)
            if not ev:
                continue
            wk = wA if k in gold_keys else max([w.get(c["id"], wmin) for c in ev.get("conditions", [])
                                                if c.get("effect") == "支持"] or [wmin])
            m = pr["eta_p"] * wk * sig(ev)
            R[up].append((pr["mu"] * (1 - pr["rho_r"]) * m, f"没用{k}{'(含正确答案)' if k in gold_keys else ''}"))
            P[ev["step"]].append((pr["rho_r"] * m, f"取到{k}(未被用)"))
        # O2 gold first appears in raw returns while the model does not hold it
        for x in mg:
            if isinstance(x, str) and x.startswith("返回:"):
                P[t].append((pr["rho_r"] * pr["eta_p"] * wA, "返回里首次出现正确答案"))
                R[up].append((pr["mu"] * (1 - pr["rho_r"]) * pr["eta_p"] * wA, "正确答案就在返回里却没用"))
        # O3 conflict not acted upon (decays over consecutive stages)
        if "冲突不改" in labels:
            R[up].append((pr["mu"] * (1 - pr["rho_r"]) * pr["eta_p"] * wA * pr["gamma_o"] ** run_conflict, "冲突不改"))
            run_conflict += 1
        else:
            run_conflict = 0
        # E3 unsupported assertions (at most two per record)
        for _ in (d.get("unsupported") or [])[:2]:
            R[up].append((pr["psi"] * pr["eta_p"] * wmin * 0.5, "无据断言"))
        # O4 ready to answer but keeps searching (query decision -> unit t)
        pos = set(d.get("position") or [])
        if "有证据不交卷" in pos:
            R[t].append((pr["mu"] * (1 - pr["eta_p"]) * pr["gamma_o"] ** run_ready, "有证据不交卷"))
            run_ready += 1
        else:
            run_ready = 0
        # W waste (query decision -> unit t)
        wl = (labels & WASTE_LABELS) | (pos & WASTE_POSITIONS)
        if "自加限定" in labels and "有进展" not in labels:
            wl.add("自加限定")
        if wl:
            R[t].append((pr["lam"] * costs.get(t, 1.0), "浪费:" + "、".join(sorted(wl))))
        # objects pursued so far (named targets, answer chain)
        pursued |= {canon(x.get("object"), known) for x in rec.get("targets", []) if (x.get("object") or "未知") != "未知"}
        ch = d.get("chain") or {}
        for o in [ch.get("answer")] + [l.get("object") for l in (ch.get("linked") or [])]:
            if o:
                pursued.add(canon(o, known))
    # final unit: P5 correct submission / E4 wrong submission
    fu = "F" if has_final else T
    view = derived[-1].get("view") or {} if derived else {}
    if outcome.get("Y"):
        P[fu].append((pr["eta_p"] * wA, "正确交卷"))
    elif outcome.get("submitted"):
        complete = bool(view) and all(_status(v) == "✔" for v in view.values())
        R[fu].append((pr["psi"] * pr["eta_p"] * wA * (0.5 if complete else 1.0),
                      "交了错误答案" + ("（链上看似齐全）" if complete else "（证据不全）")))
    # hindsight: a unit whose query surfaced useful evidence is not charged as waste
    for u in units:
        if any(tag.startswith(("取到", "返回里首次")) for _, tag in P.get(u, [])):
            R[u] = [(m, tag) for m, tag in R.get(u, []) if not tag.startswith("浪费")]
    return units, P, R


def trajectory_reward(records, derived, conds, outcome, waste_cost, params=PARAMS):
    """U = Y − beta_n·N + g·J − Y·min(W̃, w_max). SPEC §3. waste_cost = Σ lam·cost over waste units."""
    pr = params
    H, T = pr["H"], len(records)
    w = condition_weights(conds)
    best = {c: 0.0 for c in conds}
    phi = [0.0] * (H + 2)
    for t, d in enumerate(derived, start=1):
        for c, v in (d.get("view") or {}).items():
            if _status(v) == "✔":
                best[c] = max(best.get(c, 0.0), 1.0 if _direct(v) else 0.5)
        turn = t + 1                      # the view of record t is formed by the next unit
        if turn <= H:
            phi[turn] = pr["eta_p"] * sum(w.get(c, 0.0) * best[c] for c in best)
    last = min(T + 1, H)
    for k in range(2, H + 1):             # cumulative, padded with the latest value
        phi[k] = max(phi[k], phi[k - 1]) if k <= last else phi[k - 1]
    if outcome.get("Y"):
        for k in range(min(T + 1, H), H + 1):
            phi[k] = 1.0
    J = sum(phi[1:H + 1]) / H
    Y = 1 if outcome.get("Y") else 0
    N = 0 if outcome.get("submitted") else 1
    Wt = min(waste_cost, pr["w_max"]) if Y else 0.0
    return Y - pr["beta_n"] * N + pr["g"] * J - Y * Wt, dict(J=J, W=Wt)


def token_shares(units, tokens):
    """nu_u = generated tokens of unit u / all generated tokens of the trajectory (uniform if unknown)."""
    tot = sum(max(tokens.get(u, 0), 0) for u in units)
    if tot <= 0:
        return {u: 1.0 / len(units) for u in units}
    return {u: max(tokens.get(u, 0), 0) / tot for u in units}


def loo_advantages(U):
    G = len(U)
    if G < 2:
        return [0.0] * G
    s = sum(U)
    return [u - (s - u) / (G - 1) for u in U]


def assign_roles(units, P, R, confident=None, params=PARAMS):
    """Net roles. SPEC §5.1. Returns role, pi (contribution weight), r (responsibility weight)."""
    role, pi, r = {}, {}, {}
    for u in units:
        v = sum(m for m, _ in P.get(u, [])) - sum(m for m, _ in R.get(u, []))
        if params["gate_low_conf"] and confident is not None and not confident.get(u, True):
            role[u], pi[u], r[u] = "K?", 0.0, 0.0
        elif v > 1e-12:
            role[u], pi[u], r[u] = "C", v, 0.0
        elif v < -1e-12:
            role[u], pi[u], r[u] = "R", 0.0, -v
        else:
            role[u], pi[u], r[u] = "K", 0.0, 0.0
    return role, pi, r


def transfer(units, nu, A0, role, pi, r, params=PARAMS):
    """Closed-form role-based transfer. SPEC §5.2. nu: token shares (sum 1). Returns A, log."""
    cap = params["cap"]
    p = {u: max(A0, 0.0) for u in units}
    m = {u: max(-A0, 0.0) for u in units}
    C = [u for u in units if role[u] == "C"]
    Rs = [u for u in units if role[u] == "R"]
    log = dict(capped=0, dropped=0.0, moved=0.0, no_contributor=not C, no_responsible=not Rs)

    def pour(src, dst, weight, vals):
        mass = sum(nu[u] * vals[u] for u in src)
        if not dst or mass <= 0:
            return vals
        vals = dict(vals)
        for u in src:
            vals[u] = 0.0
        free, left = set(dst), mass
        while left > 1e-12 and free:
            tot = sum(nu[u] * weight[u] for u in free)
            if tot <= 0:
                break
            th = left / tot
            hit = [u for u in free if th * weight[u] > cap]
            if not hit:
                for u in free:
                    vals[u] += th * weight[u]
                left = 0.0
                break
            for u in hit:
                vals[u] += cap
                left -= nu[u] * cap
                free.discard(u)
                log["capped"] += 1
        log["moved"] += mass - max(left, 0.0)
        log["dropped"] += max(left, 0.0)          # excess beyond the cap is dropped, never returned
        return vals

    p = pour(Rs, C, pi, p)
    m = pour(C, Rs, r, m)
    for side, S, wt, x in ((m, Rs, r, params["xi_neg"]), (p, C, pi, params["xi_pos"])):
        if x > 0 and S:
            mass = sum(nu[u] * side[u] for u in S)
            tot = sum(nu[u] * wt[u] for u in S)
            if mass > 0 and tot > 0:
                for u in S:
                    side[u] = (1 - x) * side[u] + x * mass * wt[u] / tot
    return {u: p[u] - m[u] for u in units}, log


def credit_for_group(trajs, params=PARAMS):
    """trajs: list of dicts with keys records, derived, conds, outcome, tokens, costs, confident(opt), gold(opt).
    Returns per trajectory: dict(U, A_hat, A{unit: advantage}, role, events P/R, log). SPEC §6."""
    pre = []
    for tr in trajs:
        has_final = tr["outcome"].get("submitted") or tr["tokens"].get("F", 0) > 0
        units, P, R = extract_events(tr["records"], tr["derived"], tr["conds"], tr["outcome"], has_final,
                                     tr.get("costs"), tr.get("gold"), params)
        waste = sum(params["lam"] * (tr.get("costs") or {}).get(u, 1.0)
                    for u in units if any(tag.startswith("浪费") for _, tag in R.get(u, [])))
        U, info = trajectory_reward(tr["records"], tr["derived"], tr["conds"], tr["outcome"], waste, params)
        pre.append((units, P, R, U, info))
    A_hat = loo_advantages([x[3] for x in pre])
    out = []
    for tr, (units, P, R, U, info), a in zip(trajs, pre, A_hat):
        nu = token_shares(units, tr["tokens"])
        conf_u = None
        if tr.get("confident") is not None:
            T = len(tr["records"])
            conf_u = {u: True for u in units}
            for t, ok in tr["confident"].items():
                if not ok:
                    for u in (t, (t + 1) if t < T else ("F" if "F" in units else T)):
                        conf_u[u] = False
        role, pi, r = assign_roles(units, P, R, conf_u, params)
        A, log = transfer(units, nu, a, role, pi, r, params)
        out.append(dict(U=U, info=info, A_hat=a, A=A, role=role, P=dict(P), R=dict(R), nu=nu, log=log))
    return out
