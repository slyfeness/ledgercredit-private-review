# -*- coding: utf-8 -*-
"""LedgerCredit v2.2 credit module (SPEC_v2.2.md; on top of v2.1.1).

v2.2 changes (each behind a flag; all flags off reproduces v2.1.1 exactly):
1. route_errors: wrong-route errors E_route from ledger_v135 labels 知错不改 / 坚持无据候选 / 沿限定走
   (decision of query t -> unit t). One charge per unit; all route errors of a trajectory share one budget
   psi*eta*w_A, the j-th taking (1-gamma_o)*gamma_o^(j-1) of it. They replace O3 (冲突不改) and the waste tag
   自加限定(连续).
2. e3_diagnostic: unsupported assertions are diagnostics only (no E3).
3. gate_two_pass: a negative event (E/O/W) of pass a counts only if pass b has an event of the same family on
   the same unit; positive events come from pass a alone. Used when a trajectory carries records_b/derived_b.
Uptake (which facts were taken up) is decided by ledger_v135 and arrives in the records' verdicts.

v2.1.1 notes:

v2.1.1 changes (only these three):
1. time axis = executed tool calls, not model turns: record t occupies exec_counts[t] slots of the
   H-slot budget in the progress area J (all counts 1 reproduces v2.1 exactly);
2. a trajectory with give-ups but no receivers is treated as zero capacity (default drop: give-ups -> 0);
3. a group in which any trajectory lacks a complete ledger falls back to outcome-only credit (preset A).

v2.1 notes:

Changes from v2 (after three external reviews):
- events: per-condition credit budgets (strength increments only), retrieval/uptake share one budget,
  valid exclusions + adopted refutations share one small budget; stricter omission admission
  (only pursued objects, never used later; conflict handled by verification is not an omission);
  unsupported assertions count only when they feed a decision; raw gold-string hits are diagnostic only;
  self-imposed restriction is waste only when repeated without progress; one waste charge per unit;
  omission repeats use B·(1−γ)·γ^(j−1) so mu = 1 − gamma_o; gold-dependent events form a separate
  "privileged" layer (off by default).
- roles: pure contributor / pure responsible / mixed-or-unknown (unchanged); waste is ignored when a unit
  has real progress; the final unit F is protected (keeps the trajectory advantage).
- allocation: one capped water-filling allocation of the movable budget by event size
  (stage totals ∝ event size, per-token = share / tokens), receivers capped at kappa·|Â|; no second
  re-split; infeasible cases follow `infeasible` ("abstain" | "partial" | "drop"). In failed trajectories
  waste weighs w_fail_waste when the trajectory has errors or omissions.
- progress for U: best single non-refuted candidate's coverage (no splicing across candidates).
Generic code, no dataset content.
"""
from collections import defaultdict

from ledger_v134 import canon, same

PARAMS = dict(
    H=20, beta_n=0.2, g=0.3, eta_p=0.5, w_max=0.2,
    lam=0.05,           # waste size per unit of normalized cost
    rho_r=0.5,          # retrieval share of a condition's credit budget
    psi=1.0,            # error size multiplier
    gamma_o=0.5,        # repeat decay; omission share of a budget is (1-gamma_o)*gamma_o^(j-1)  (mu = 1-gamma_o)
    eps_x=0.25,         # exclusion/refutation budget as a fraction of eta_p*w_A
    kappa=3.0,          # receivers' per-token |A| <= kappa*|Â|
    w_fail_waste=0.1,   # weight of waste among responsibilities in failed trajectories that have E or O
    privileged=False,   # gold-dependent events (excluded the gold answer; belief-point positions)
    gate_low_conf=False,
    infeasible="drop",
    route_errors=True,      # v2.2: wrong-route errors (ledger_v135 labels)
    e3_diagnostic=True,     # v2.2: unsupported assertions are diagnostics only
    gate_two_pass=True,     # v2.2: negative events need both passes (when pass b is supplied)
)
ROUTE_LABELS = ("知错不改", "坚持无据候选", "沿限定走")
WASTE_LABELS = {"重复核实", "原地打转", "严格重复", "追已排除"}


def condition_weights(conds):
    rest = [c for c in conds if c != "A"]
    return {c: (0.5 if c == "A" else 0.5 / max(1, len(rest))) for c in conds}


def _st(v):
    return v[0] if isinstance(v, (list, tuple)) else v


def _direct(v):
    return bool(v[2]) if isinstance(v, (list, tuple)) and len(v) > 2 else False


def _qtext(rec):
    q = rec.get("query")
    return " ".join(q) if isinstance(q, list) else str(q or "")


def extract_events(records, derived, conds, outcome, has_final, costs=None, gold=None, params=PARAMS):
    pr = params
    T = len(records)
    units = list(range(1, T + 1)) + (["F"] if has_final else [])
    proc = lambda t: (t + 1) if t < T else ("F" if has_final else T)
    costs = costs or {}
    w = condition_weights(conds)
    wA, wmin = w.get("A", 0.5), min(w.values())
    g_, eta = pr["gamma_o"], pr["eta_p"]
    sig = lambda ev: 1.0 if ev.get("strength") == "直接" else 0.5
    P, R, DIAG = defaultdict(list), defaultdict(list), defaultdict(list)
    known, registry = [], {}
    s_max = defaultdict(float)          # condition completion strength reached so far
    ret_left = {c: pr["rho_r"] * eta * w[c] for c in conds}
    up_left = {c: (1 - pr["rho_r"]) * eta * w[c] for c in conds}
    x_budget, x_count = pr["eps_x"] * eta * wA, 0
    adopted, pursued, excluded_objs = set(), set(), set()
    later_adopt = defaultdict(set)      # key -> records where it was (late) adopted
    for t, rec in enumerate(records, start=1):
        for k in rec.get("earlier_adopted", []):
            later_adopt[k].add(t)
    future_targets = []                 # per record: canonical-free target names of records after t
    for t in range(T):
        names = []
        for rec in records[t + 1:]:
            names += [x.get("object") for x in rec.get("targets", []) if (x.get("object") or "未知") != "未知"]
            names.append(_qtext(rec))
        future_targets.append(names)
    run_conflict = run_ready = run_restrict = 0
    route_count = 0

    def give_x(unit, tag):
        nonlocal x_count
        P[unit].append((x_budget * (1 - g_) * g_ ** x_count, tag))
        x_count += 1

    for t, (rec, d) in enumerate(zip(records, derived), start=1):
        up = proc(t)
        for ev in rec.get("evidence", []):
            registry[ev["key"]] = dict(ev, about=canon(ev.get("about"), known), step=t)
        labels = set(d.get("labels") or [])
        pos = set(d.get("position") or [])
        ch = d.get("chain") or {}
        members = [o for o in [ch.get("answer")] + [l.get("object") for l in (ch.get("linked") or [])] if o]
        nxt = records[t] if t < T else None
        nxt_names = ([x.get("object") for x in nxt.get("targets", [])] + [_qtext(nxt)]) if nxt else []
        # ---------- P: adoption -> condition-strength increments (uptake to proc(t), retrieval to origin)
        keys = [k for k, v in (rec.get("verdicts") or {}).items()
                if (v.get("verdict") if isinstance(v, dict) else v) == "采纳"]
        keys += [k for k in rec.get("earlier_adopted", []) if k not in keys]
        for k in keys:
            if k in adopted or k not in registry:
                continue
            adopted.add(k)
            ev = registry[k]
            for cc in ev.get("conditions", []):
                c = cc["id"]
                if c not in w:
                    continue
                if cc.get("effect") == "冲突":          # adopted refutation: shares the exclusion budget
                    give_x(up, f"采纳反证{k}")
                    continue
                inc = max(0.0, sig(ev) - s_max[c])
                if inc <= 0:
                    continue
                s_max[c] += inc
                u_amt = min(up_left[c], (1 - pr["rho_r"]) * eta * w[c] * inc)
                r_amt = min(ret_left[c], pr["rho_r"] * eta * w[c] * inc)
                up_left[c] -= u_amt
                ret_left[c] -= r_amt
                if u_amt > 0:
                    P[up].append((u_amt, f"采纳{k}{'(迟)' if k in rec.get('earlier_adopted', []) else ''}"))
                if r_amt > 0:
                    P[ev["step"]].append((r_amt, f"取到{k}"))
        # ---------- exclusions (E or small P)
        gold_hits = {x[3:] for x in (d.get("missed_gold") or []) if isinstance(x, str) and x.startswith("排除:")}
        e_objs = set()
        for ex in d.get("excluded_now") or []:
            obj = ex.get("object")
            bad = ex.get("basis") in ("题外", "无依据") or ex.get("valid") == "不成立"
            had_clue = any(same(e["about"], obj) and any(c.get("effect") == "支持" for c in e.get("conditions", []))
                           for e in registry.values())
            if pr["privileged"] and gold and same(obj, gold):
                R[up].append((pr["psi"] * eta * wA, f"排除正确答案{obj}"))
                e_objs.add(obj)
            elif bad and had_clue:
                R[up].append((pr["psi"] * eta * wA * pr["eps_x"], f"无效排除{obj}"))
                e_objs.add(obj)
            elif ex.get("basis") == "条件" and ex.get("valid") == "成立" and canon(obj, known) in pursued:
                give_x(up, f"有效排除{obj}")
            if gold and any(same(obj, gh) for gh in gold_hits):
                DIAG[up].append("（诊断）排除了含正确答案线索的对象")
            excluded_objs.add(canon(obj, known))
        # ---------- O1: ignored useful evidence about pursued objects, never used later
        missed = list(d.get("missed") or [])
        gold_keys = {x for x in (d.get("missed_gold") or []) if isinstance(x, str) and x.startswith("E")}
        for k in missed + [k for k in (d.get("unused") or []) if k not in missed]:
            ev = registry.get(k)
            if not ev or ev.get("broad") == "是" or any(same(ev["about"], o) for o in e_objs):
                continue
            if any(tt > t for tt in later_adopt.get(k, ())):
                continue                                   # used later: a late adoption, not an omission
            if any(isinstance(n, str) and n and (same(ev["about"], n) or ev["about"] in n) for n in future_targets[t - 1]):
                continue                                   # the object was taken up later
            sup = [c["id"] for c in ev.get("conditions", []) if c.get("effect") == "支持" and c["id"] in w]
            if not sup:
                continue
            cid = max(sup, key=lambda c: w[c])
            wk = wA if (pr["privileged"] and k in gold_keys) else w[cid]
            budget = (1 - pr["rho_r"]) * eta * wk * sig(ev)
            R[up].append(((1 - g_) * budget, f"没用{k}"))
            r_amt = min(ret_left[cid], pr["rho_r"] * eta * w[cid] * sig(ev))
            if r_amt > 0:                                  # P2: the query that surfaced it still gets retrieval credit
                ret_left[cid] -= r_amt
                P[ev["step"]].append((r_amt, f"取到{k}(未被用)"))
        for x in d.get("missed_gold") or []:
            if isinstance(x, str) and x.startswith("返回:"):
                DIAG[t].append("（诊断）返回原文出现正确答案字符串")
        # ---------- O3: a known conflict on the current answer, not handled
        route = [x for x in ROUTE_LABELS if x in labels] if pr["route_errors"] else []
        if route:
            R[t].append((pr["psi"] * eta * wA * (1 - g_) * g_ ** route_count, "错误路线:" + "、".join(route)))
            route_count += 1
        if "冲突不改" in labels and not pr["route_errors"]:
            ans = ch.get("answer")
            verifying = bool(ans) and any(isinstance(n, str) and n and (same(ans, n) or ans in n) for n in nxt_names)
            if not verifying:
                R[up].append(((1 - g_) * g_ ** run_conflict * (1 - pr["rho_r"]) * eta * wA, "冲突不改"))
                run_conflict += 1
        else:
            run_conflict = 0
        # ---------- E3: unsupported assertions that feed a decision
        used_text = " ".join([_qtext(nxt) if nxt else ""] + [str(e.get("reason", "")) for e in d.get("excluded_now") or []]
                             + [str(o) for o in members])
        n_e3 = 0
        for a in d.get("unsupported") or []:
            toks = [str(x) for x in a.get("tokens", []) if str(x).strip()]
            if toks and any(tk in used_text for tk in toks) and n_e3 < 2:
                if pr["e3_diagnostic"]:
                    DIAG[up].append("（诊断）无据断言被用于决策")
                else:
                    R[up].append((pr["psi"] * eta * wmin * 0.5, "无据断言(被用于决策)"))
                n_e3 += 1
        # ---------- O4 (ready but keeps searching): general uses all-conditions-supported; belief point is privileged
        ready_general = "已够还查" in pos
        ready_priv = pr["privileged"] and ("有证据不交卷" in pos)
        if (ready_general and not outcome.get("submitted")) or ready_priv:
            R[t].append(((1 - g_) * g_ ** run_ready * (1 - eta), "有证据不交卷"))
            run_ready += 1
        else:
            run_ready = 0
        # ---------- W: one waste charge per unit (query decision -> unit t)
        wl = labels & WASTE_LABELS
        if "已够还查" in pos:
            wl.add("已够还查")
        if pr["privileged"] and "信念后核实" in pos:
            wl.add("信念后核实")
        if "查没问的" in labels:
            wl.add("查没问的")
        restricted = any((x.get("restriction") or "").strip() for x in rec.get("targets", []))
        run_restrict = run_restrict + 1 if (restricted and "有进展" not in labels) else 0
        if run_restrict >= 2 and not pr["route_errors"]:
            wl.add("自加限定(连续)")
        if wl:
            R[t].append((pr["lam"] * costs.get(t, 1.0), "浪费:" + "、".join(sorted(wl))))
        pursued |= {canon(x.get("object"), known) for x in rec.get("targets", []) if (x.get("object") or "未知") != "未知"}
        pursued |= {canon(o, known) for o in members}
    # hindsight: a unit whose query surfaced useful evidence is not charged as waste
    for u in units:
        if any(tag.startswith("取到") for _, tag in P.get(u, [])):
            R[u] = [(m, tag) for m, tag in R.get(u, []) if not tag.startswith("浪费")]
    return units, P, R, DIAG


def best_candidate_progress(derived, conds):
    """p per record: best single non-refuted candidate's coverage seen so far (no splicing)."""
    w = condition_weights(conds)
    hist, out, excluded = [], [], set()
    for d in derived:
        for ex in d.get("excluded_now") or []:
            excluded.add(str(ex.get("object")))
        ch = d.get("chain") or {}
        ans = ch.get("answer")
        view = d.get("view") or {}
        cov = sum(w.get(c, 0.0) * (1.0 if _direct(v) else 0.5) for c, v in view.items() if _st(v) == "✔")
        if ans:
            hist.append((ans, cov))
        alive = [cv for a, cv in hist if not any(same(a, e) for e in excluded) or same(a, ans or "")]
        out.append(max(alive) if alive else 0.0)
    return out


def trajectory_reward(records, derived, conds, outcome, waste_cost, params=PARAMS, exec_counts=None):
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


def token_shares(units, tokens):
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


def assign_roles(units, P, R, Y, confident=None, params=PARAMS):
    """Roles: 'F' (protected), 'C', 'R', 'K' (mixed/unknown). Returns role, weight e (π for C, r for R)."""
    def eo(u):
        return sum(m for m, t in R.get(u, []) if not t.startswith("浪费"))

    def ww(u):
        return sum(m for m, t in R.get(u, []) if t.startswith("浪费"))

    any_eo = any(eo(u) > 0 for u in units if u != "F")
    role, e = {}, {}
    for u in units:
        pi = sum(m for m, _ in P.get(u, []))
        if u == "F":
            role[u], e[u] = "F", 0.0
        elif params["gate_low_conf"] and confident is not None and not confident.get(u, True):
            role[u], e[u] = "K", 0.0
        elif pi > 0 and eo(u) == 0:
            role[u], e[u] = "C", pi                       # waste is ignored when a unit made real progress
        elif pi > 0:
            role[u], e[u] = "K", 0.0                      # mixed: unchanged
        else:
            r = eo(u) + (ww(u) if (Y or not any_eo) else params["w_fail_waste"] * ww(u))
            role[u], e[u] = ("R", r) if r > 0 else ("K", 0.0)
    return role, e


def allocate(units, nu, A_hat, role, e, params=PARAMS):
    """One capped water-filling allocation. Returns A, log."""
    A = {u: A_hat for u in units}
    log = dict(mode="none", infeasible=False, moved=0.0, dropped=0.0, receivers=0)
    if abs(A_hat) < 1e-12:
        return A, log
    S = [u for u in units if role[u] in ("C", "R")]
    recv = [u for u in S if role[u] == ("C" if A_hat > 0 else "R") and e[u] > 0]
    give = [u for u in S if u not in recv]
    if not give:
        log["mode"] = "nothing_to_move"
        return A, log
    if not recv:                                         # v2.1.1: zero capacity, handled as infeasible below
        log["no_receiver"] = True
    B = abs(A_hat) * sum(nu[u] for u in S)
    amax = params["kappa"] * abs(A_hat)
    capacity = sum(nu[u] * amax for u in recv)
    sign = 1.0 if A_hat > 0 else -1.0
    log["receivers"] = len(recv)
    if B > capacity + 1e-12:
        log["infeasible"] = True
        mode = params["infeasible"]
        if mode == "abstain":
            log["mode"] = "abstain"
            return A, log
        for u in recv:
            A[u] = sign * amax
        left = B - capacity
        if mode == "partial":                                # give-ups keep part of their credit, conservation holds
            gt = sum(nu[u] for u in give)
            for u in give:
                A[u] = sign * left / gt
            log["mode"] = "partial"
        else:                                                # drop
            for u in give:
                A[u] = 0.0
            log["dropped"] = left
            log["mode"] = "drop"
        log["moved"] = capacity
        return A, log
    # water-filling: b_u = min(nu_u*amax, theta*e_u), sum b_u = B
    order = sorted(recv, key=lambda u: nu[u] * amax / e[u])
    rem_B, rem_w = B, sum(e[u] for u in recv)
    b = {}
    for i, u in enumerate(order):
        theta = rem_B / rem_w
        if theta * e[u] > nu[u] * amax:
            b[u] = nu[u] * amax
            rem_B -= b[u]
            rem_w -= e[u]
        else:
            for v in order[i:]:
                b[v] = theta * e[v]
            break
    for u in recv:
        A[u] = sign * b[u] / nu[u] if nu[u] > 0 else 0.0
    for u in give:
        A[u] = 0.0
    log["mode"], log["moved"] = "transfer", B
    return A, log


def ledger_complete(tr):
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


def event_family(tag):
    for prefix, fam in (("浪费", "W"), ("错误路线", "route"), ("无效排除", "excl"), ("排除正确答案", "excl"),
                        ("没用", "O1"), ("冲突不改", "O3"), ("有证据不交卷", "O4"), ("无据断言", "E3")):
        if tag.startswith(prefix):
            return fam
    return tag


def gate_two_pass(R_a, R_b):
    """Keep a negative event of pass a only if pass b has one of the same family on the same unit."""
    out = {}
    for u, items in R_a.items():
        fams_b = {event_family(t) for _, t in R_b.get(u, [])}
        kept = [(m, t) for m, t in items if event_family(t) in fams_b]
        if kept:
            out[u] = kept
    return out


def credit_for_group(trajs, params=PARAMS):
    if not all(ledger_complete(tr) for tr in trajs):
        return outcome_only_group(trajs, params)
    pre = []
    for tr in trajs:
        has_final = tr["outcome"].get("submitted") or tr["tokens"].get("F", 0) > 0
        units, P, R, D = extract_events(tr["records"], tr["derived"], tr["conds"], tr["outcome"], has_final,
                                        tr.get("costs"), tr.get("gold"), params)
        if params["gate_two_pass"] and tr.get("records_b") is not None and tr.get("derived_b") is not None:
            _, _, R_b, _ = extract_events(tr["records_b"], tr["derived_b"], tr["conds"], tr["outcome"], has_final,
                                          tr.get("costs"), tr.get("gold"), params)
            R = gate_two_pass(R, R_b)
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
