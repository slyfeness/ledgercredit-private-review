# -*- coding: utf-8 -*-
"""Offline audit of the event-weighted credit transfer on existing v13.4 chains (no new Judge calls).

Units: tool stage t = think_t + query_t (+ return_t as observation); Final unit F = final think + answer.
Index rule: record t's targets/query/evidence belong to unit t; record t's processing
(verdicts, earlier_adopted, exclusions, answer chain, assertions) was judged from the NEXT think,
so it belongs to unit t+1 (or F for the last record).
"""
import ast, collections, glob, json, os, sys

CODEX = "C:/Users/24413/.codex"
V134 = f"{CODEX}/chain-v134-scale-20261125"
sys.path.insert(0, V134)
import ledger_v134 as L

RHO_R, PSI, MU, GAMMA_O, LAM, CAP = 0.5, 1.0, 0.5, 0.5, 0.05, 1.0
WASTE = {"重复核实", "原地打转", "严格重复", "查没问的", "追已排除"}
WASTE_POS = {"已够还查", "信念后核实"}

sel = json.load(open(f"{CODEX}/chain-extract-v7-20261124/SELECTION.json", encoding="utf-8"))
GROUP = {q: v["group"] for q, v in sel["traces"].items()}
for r in json.load(open(f"{CODEX}/chain-v13-scale-20261125/SELECTION_v13.json", encoding="utf-8"))["selected"]:
    GROUP[r["query_id"]] = r["group"]


GOLD = {}
_ga = json.load(open(f"{CODEX}/chain-reader-v81-20261124/grading_all.internal.json", encoding="utf-8"))["gold"]
GOLD.update({q: v[0] for q, v in _ga.items()})
_gh = json.load(open(f"{CODEX}/chain-v113-holdout-20261124/grading_v113.internal.json", encoding="utf-8"))
GOLD.update({q: v["gold"][0] for q, v in _gh.items()})
GOLD.update(json.load(open(f"{CODEX}/chain-v13-scale-20261125/GOLD_NEW.json", encoding="utf-8"))["gold"])


def lit(x):
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except Exception:
            return x
    return x


def req(call, i=0):
    it = call[i] if isinstance(call, list) else call
    return json.loads(it["attempts"][0]["receipt"]["request"]["messages"][1]["content"])


def text_len(v):
    v = lit(v)
    if isinstance(v, list):
        return sum(len(x.get("text", "")) if isinstance(x, dict) else len(str(x)) for x in v)
    return len(str(v or ""))


def load_judge(q, run="a"):
    rows = [json.loads(l) for l in open(f"{V134}/results_v134/STATE/{q}__rep1/{run}.jsonl", encoding="utf-8")]
    recs = [r["record"] for r in rows]
    der = [{k: lit(v) for k, v in r["derived"].items()} for r in rows]
    q1 = req(rows[0]["calls"]["Q1"])
    conds = [c["id"] for c in lit(q1["条件清单"])]
    # generated-length proxy per unit: pre-call think + query; final unit: last next-think + formal answer
    lens = []
    for r in rows:
        d = req(r["calls"]["Q1"])
        lens.append(text_len(d["调用前思考"]) + text_len(d["本次查询"]))
    last = req(rows[-1]["calls"]["Q3"])
    flen = text_len(last.get("下一轮思考")) + text_len(last.get("正式答案"))
    conf = {}
    p = f"{V134}/results_v134/CONFIDENCE/{q}__rep1/CONFIDENCE.jsonl"
    if not os.path.exists(p):
        cand = glob.glob(f"{V134}/results_v134/CONFIDENCE/{q}__rep1*")
        p = cand[0] if cand else None
        if p and os.path.isdir(p):
            inner = glob.glob(p + "/*")
            p = inner[0] if inner else None
    if p:
        for l in open(p, encoding="utf-8"):
            c = json.loads(l)
            conf[int(c["step"])] = c["agree"]
    return recs, der, conds, lens, flen, conf, q1["题目原文"]


def build_units(recs, der, conds, lens, flen, group, conf=None, use_conf=False, q=None, opts=None):
    opts = opts or {}
    gold = GOLD.get(q)
    T = len(recs)
    has_F = flen > 0 or group in ("C", "W")
    units = list(range(1, T + 1)) + (["F"] if has_F else [])
    proc = lambda t: (t + 1) if t < T else ("F" if has_F else T)
    w = {c: (0.5 if c == "A" else 0.5 / max(1, len([x for x in conds if x != "A"]))) for c in conds}
    P = collections.defaultdict(list)   # unit -> [(magnitude, why)]
    R = collections.defaultdict(list)
    known, registry, slots, adopted = [], {}, {}, set()
    pursued = set()          # objects that were named targets or in the answer chain
    conflict_run = 0
    ready_run = 0
    for t, (rec, d) in enumerate(zip(recs, der), start=1):
        u_proc = proc(t)
        for ev in rec.get("evidence", []):
            e = dict(ev, about=L.canon(ev.get("about"), known), step=t)
            registry[e["key"]] = e
        tg_objs = {L.canon(x.get("object"), known) for x in rec.get("targets", []) if (x.get("object") or "未知") != "未知"}
        tg_conds = {c for x in rec.get("targets", []) for c in (x.get("conditions") or [])}
        # ---- adoption -> resolution events (uptake to processing unit, retrieval share to origin unit)
        keys = [k for k, v in (rec.get("verdicts") or {}).items() if (v.get("verdict") if isinstance(v, dict) else v) == "采纳"]
        keys += [k for k in rec.get("earlier_adopted", []) if k not in keys]
        for k in keys:
            if k in adopted or k not in registry:
                continue
            adopted.add(k)
            ev = registry[k]
            s = ev["step"]
            for cc in ev.get("conditions", []):
                slot = (ev["about"], cc["id"])
                st = "✘" if cc.get("effect") == "冲突" else "✔"
                cur = slots.get(slot)
                if cur is None or (st == "✘" and cur != "✘"):
                    slots[slot] = st
                    m = 0.5 * w.get(cc["id"], 0.1) * (1.0 if ev.get("strength") == "直接" else 0.5)
                    late = k in rec.get("earlier_adopted", [])
                    P[u_proc].append(((1 - RHO_R) * m, f"采纳{k}{'(迟)' if late else ''}"))
                    P[s].append((RHO_R * m, f"取到{k}"))
        # ---- exclusions
        excl_now = d.get("excluded_now") or []
        mg = d.get("missed_gold") or []
        gold_excl = {x[3:] for x in mg if isinstance(x, str) and x.startswith("排除:")}
        if opts.get("strict_gold") and gold:
            gold_excl = {o for o in gold_excl if L.same(o, gold)}
        for ex in excl_now:
            obj = ex.get("object")
            is_gold = any(L.same(obj, g) for g in gold_excl)
            bad = ex.get("basis") in ("题外", "无依据") or ex.get("valid") == "不成立"
            had_clue = any(L.same(e["about"], obj) and any(c.get("effect") == "支持" for c in e.get("conditions", []))
                           for e in registry.values())
            if is_gold:
                R[u_proc].append((PSI * 0.5 * w.get("A", 0.5), f"排除正确答案{obj}"))
            elif bad and had_clue:
                R[u_proc].append((PSI * 0.5 * w.get("A", 0.5) * 0.25, f"无效排除{obj}"))
            elif ex.get("basis") == "条件" and ex.get("valid") == "成立" and L.canon(obj, known) in pursued:
                P[u_proc].append((0.5 * w.get("A", 0.5) * 0.25, f"有效排除{obj}"))
        # ---- omissions (judged from next think -> processing unit)
        missed = list(d.get("missed") or [])
        unused = [k for k in (d.get("unused") or []) if k not in missed]
        gold_keys = {x for x in mg if isinstance(x, str) and x.startswith("E")}
        for k in missed + unused:
            ev = registry.get(k)
            if not ev:
                continue
            ws = max([w.get(c["id"], 0.1) for c in ev.get("conditions", []) if c.get("effect") == "支持"] or [0.1])
            if k in gold_keys:
                ws = w.get("A", 0.5)
            m = 0.5 * ws * (1.0 if ev.get("strength") == "直接" else 0.5)
            R[u_proc].append((MU * (1 - RHO_R) * m, f"没用{k}{'(含正确答案)' if k in gold_keys else ''}"))
            if opts.get("exposure"):
                P[ev["step"]].append((RHO_R * m, f"取到{k}(未被用)"))
        for x in mg:
            if isinstance(x, str) and x.startswith("返回:"):
                P[t].append((RHO_R * 0.5 * w.get("A", 0.5), "返回里首次出现正确答案"))
                R[u_proc].append((MU * (1 - RHO_R) * 0.5 * w.get("A", 0.5), "正确答案就在返回里却没用"))
        labels = set(d.get("labels") or [])
        if "冲突不改" in labels:
            R[u_proc].append((MU * (1 - RHO_R) * 0.5 * w.get("A", 0.5) * (GAMMA_O ** conflict_run), "冲突不改"))
            conflict_run += 1
        else:
            conflict_run = 0
        # ---- unsupported assertions (minor error, processing unit)
        for a in (d.get("unsupported") or [])[:2]:
            R[u_proc].append((PSI * 0.5 * min(w.values()) * 0.5, "无据断言"))
        # ---- waste / position (query decision -> unit t)
        pos = set(d.get("position") or [])
        if "有证据不交卷" in pos:
            R[t].append((MU * 0.5 * (GAMMA_O ** ready_run), "有证据不交卷"))
            ready_run += 1
        else:
            ready_run = 0
        wl = (labels & WASTE) | (pos & WASTE_POS)
        if "自加限定" in labels and "有进展" not in labels:
            wl.add("自加限定")
        if wl:
            R[t].append((LAM, "浪费:" + "、".join(sorted(wl))))
        # ---- bookkeeping of pursued objects (after this record)
        pursued |= tg_objs
        ch = d.get("chain") or {}
        for o in [ch.get("answer")] + [l.get("object") for l in (ch.get("linked") or [])]:
            if o:
                pursued.add(L.canon(o, known))
    # ---- final unit
    view = der[-1].get("view") or {}
    p_final = sum(w.get(c, 0) for c, v in view.items() if (v[0] if isinstance(v, (list, tuple)) else v) == "✔")
    fu = "F" if has_F else T
    if group == "C":
        P[fu].append(((0.5 * w.get("A", 0.5)) if opts.get("completion_small") else (1 - 0.5 * p_final), "正确交卷"))
    elif group == "W":
        complete = all((v[0] if isinstance(v, (list, tuple)) else v) == "✔" for v in view.values()) if view else False
        R[fu].append((PSI * 0.5 * w.get("A", 0.5) * (0.5 if complete else 1.0), "交了错误答案" + ("（链上看似齐全）" if complete else "（证据不全）")))
    if opts.get("hindsight_waste"):
        for u in units:
            if any(w.startswith("取到") or w.startswith("返回里首次") for _, w in P.get(u, [])):
                R[u] = [(m, w) for m, w in R.get(u, []) if not w.startswith("浪费")]
    nu_raw = {u: (lens[u - 1] if u != "F" else flen) or 1 for u in units}
    tot = sum(nu_raw.values())
    nu = {u: nu_raw[u] / tot for u in units}
    unsure = set()
    if use_conf and conf:
        for s, ok in conf.items():
            if not ok:
                unsure |= {s, proc(s)}
    return units, P, R, nu, unsure


def transfer(units, P, R, nu, A0, unsure=frozenset(), opts=None):
    opts = opts or {}
    pi = {u: sum(m for m, _ in P.get(u, [])) for u in units}
    r = {u: sum(m for m, _ in R.get(u, [])) for u in units}
    role = {}
    for u in units:
        if u in unsure:
            role[u] = "K?"
        elif opts.get("net_roles"):
            v = pi[u] - r[u]
            role[u] = "C" if v > 1e-12 else ("R" if v < -1e-12 else "K")
            if v > 0:
                pi[u], r[u] = v, 0.0
            elif v < 0:
                pi[u], r[u] = 0.0, -v
        elif pi[u] > 0 and r[u] == 0:
            role[u] = "C"
        elif r[u] > 0 and pi[u] == 0:
            role[u] = "R"
        else:
            role[u] = "K"
    p = {u: max(A0, 0) for u in units}
    m = {u: max(-A0, 0) for u in units}
    C = [u for u in units if role[u] == "C"]
    Rr = [u for u in units if role[u] == "R"]
    capped = 0

    def pour(src, dst, weight, vals):
        nonlocal capped
        mass = sum(nu[u] * vals[u] for u in src)
        if not dst or mass <= 0:
            return vals, 0.0
        vals = dict(vals)
        for u in src:
            vals[u] = 0.0
        free, left = set(dst), mass
        while left > 1e-12 and free:
            tot = sum(nu[u] * weight[u] for u in free)
            if tot <= 0:
                break
            th = left / tot
            hit = [u for u in free if th * weight[u] > CAP]
            if not hit:
                for u in free:
                    vals[u] += th * weight[u]
                left = 0
                break
            for u in hit:
                vals[u] += CAP
                left -= nu[u] * CAP
                free.discard(u)
                capped += 1
        if left > 1e-12 and not opts.get("drop_excess"):
            back = sum(nu[u] for u in src)
            for u in src:
                vals[u] += left / back
        return vals, mass - max(left, 0)

    p, moved_p = pour(Rr, C, pi, p)
    m, moved_m = pour(C, Rr, r, m)
    xi = opts.get("xi", 0.0)
    if xi > 0 and Rr:   # re-split part of the negative mass inside the responsible set by responsibility size
        MR = sum(nu[u] * m[u] for u in Rr)
        tot = sum(nu[u] * r[u] for u in Rr)
        if MR > 0 and tot > 0:
            for u in Rr:
                m[u] = (1 - xi) * m[u] + xi * MR * r[u] / tot
    if opts.get("xi_pos", xi) > 0 and C:    # same for positive mass inside the contributor set
        xi = opts.get("xi_pos", xi)
        PC = sum(nu[u] * p[u] for u in C)
        tot = sum(nu[u] * pi[u] for u in C)
        if PC > 0 and tot > 0:
            for u in C:
                p[u] = (1 - xi) * p[u] + xi * PC * pi[u] / tot
    A = {u: p[u] - m[u] for u in units}
    return A, role, pi, r, moved_p + moved_m, capped


def audit_traj(q, recs, der, conds, lens, flen, conf, use_conf=False, opts=None, group=None):
    g = group or GROUP[q]
    A0 = 1.0 if g == "C" else -1.0
    units, P, R, nu, unsure = build_units(recs, der, conds, lens, flen, g, conf, use_conf, q=q, opts=opts)
    A, role, pi, r, moved, capped = transfer(units, P, R, nu, A0, unsure, opts=opts)
    mean = sum(nu[u] * A[u] for u in units)
    return dict(q=q, group=g, units=units, P=P, R=R, nu=nu, A=A, role=role, pi=pi, r=r, moved=moved, capped=capped, mean=mean)


if __name__ == "__main__":
    pass
