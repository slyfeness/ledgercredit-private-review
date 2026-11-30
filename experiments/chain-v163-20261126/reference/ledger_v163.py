"""v16.3 chain builder (v16.2 + token-level premise filter, confirmations for targeted bridge objects, evidence upgrades memory-only confirmations, behavioural uptake check, majority voting for T and Q; earlier: v16.1 + conflict handling from behaviour, repeat conflict = 先放着, final-step 圆过去 over earlier bets, no 回头 for the held object, ask about denials of related objects): the one-shot chain writing is split into small Judge calls, and the program keeps the ledger.

Per trajectory and pass:
  run_targets   T  (per step, in order)   what this query looks for, same-target steps, self-added premises
  run_docs      D / DG (per new document) relevant sentences, quoted verbatim; DG also sees the gold answer.
                No ledger input, so one D (or DG) run is shared by every arm with the same gold setting.
  run_chain     per step, in order, in one of two modes:
     mode="open"   C  (per step)  the Judge reads the thinking, given the ledger, and lists what really changed
     mode="query"  the program reads the change off the NEXT query (T of step t+1) plus the returned facts,
                   and Q (per step) only answers narrow questions about the short after-reading thinking:
                   what it now bets on, why it dropped something, whether it noticed a contradiction
     then          V  (per rejection with a stated reason)  does the reason hold against the facts
                   program: verify quotes, drop "not new" against the ledger, find unheeded facts,
                   update the ledger, render the line 想做什么｜拿到什么｜转折

The Judge client is supplied by the caller: judge(kind, system_text, user_obj) -> parsed dict or None (None = unjudged).
"""
import re

TURN_TYPES = ["新候选", "确认", "否定", "冲突", "回头", "换方向"]
HANDLING = ["去核实", "先放着", "圆过去"]
STOP = {"the", "and", "school", "college", "university", "of", "for", "with", "from", "that", "this", "award", "prize"}
MAX_PRIOR_FACTS = 60
UNKNOWN = "未知"


# ---------------------------------------------------------------- text helpers
def norm(s):
    s = (s or "").lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip()


def key(s):
    return re.sub(r"[\W_]+", "", (s or "").lower())


def same(a, b):
    a, b = key(a), key(b)
    if not a or not b:
        return False
    return a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a))


def quoted(quote, text):
    q = norm(quote).strip(" .,;:!?\"'")
    return bool(q) and len(q) <= 600 and q in norm(text)


def tokens(name):
    return [w for w in re.findall(r"[a-z0-9À-ɏ一-鿿]+", (name or "").lower()) if len(w) >= 4 and w not in STOP]


def mentioned(name, text):
    if not name or key(name) == key(UNKNOWN):
        return False
    t = norm(text)
    if key(name) and key(name) in key(t):
        return True
    words = set(re.findall(r"[a-z0-9À-ɏ一-鿿]+", t))
    return any(w in words for w in tokens(name))


def seg_text(segs):
    return " ".join(s["text"] for s in segs or [])


def named(res):
    return [x["object"] for x in (res or {}).get("targets", []) if x["object"] and key(x["object"]) != key(UNKNOWN)]


PREMISE_FILTER = True
TOKEN_FILTER = True
TOKEN_KNOWN = 0.8
TARGET_CONFIRM = True
EV_CONFIRM = True
UPTAKE = True
DIR_MODE = "none"   # v16.1: no program 换方向 (settings flicker made them noise); options: all | no_setting_add | none


def filter_premises(inp, T):
    """Drop a 'premise' whose quote already appears in the question or in documents returned before this step:
    narrowing to something the returns showed, or to the question's own words, is not self-added."""
    import copy
    T = copy.deepcopy(T)
    qkey = key(inp["question"])
    qwords = set(re.findall(r"[a-z0-9À-ɏ]+", inp["question"].lower()))
    seen_words = set()
    seen_text = ""
    gone = set()
    for st in inp["steps"]:
        t = st["step"]
        res = T.get(t)
        if res:
            keep = []
            for p in res["new_premises"]:
                k = key(p["quote"])
                toks = [w for w in re.findall(r"[a-z0-9]+", p["quote"].lower()) if len(w) >= 3]
                in_q = bool(toks) and all(w in qkey for w in toks)
                wt = [w for w in re.findall(r"[a-z0-9À-ɏ]+", p["quote"].lower()) if len(w) >= 3 and w not in STOP]
                known_w = qwords | seen_words
                mostly_known = bool(wt) and sum(w in known_w for w in wt) / len(wt) >= TOKEN_KNOWN if TOKEN_FILTER else False
                if k and (k in seen_text or in_q or mostly_known):
                    gone.add(p["id"]); continue
                keep.append(p)
            res["new_premises"] = keep
            res["still_used"] = [i for i in res["still_used"] if i not in gone]
        seen_text += " ".join(key(d.get("text", "")) for d in st["docs"] if d["status"] == "新")
        for d in st["docs"]:
            if d["status"] == "新":
                seen_words |= set(re.findall(r"[a-z0-9À-ɏ]+", (d.get("text") or "").lower()))
    return T


def target_sig(res):
    return {(key(x["object"]), tuple(sorted(x["conditions"]))) for x in (res or {}).get("targets", [])}


def in_list(name, items):
    return any(same(name, x["object"]) for x in items)


def has(name, names):
    return any(same(name, n) for n in names)


# ---------------------------------------------------------------- T: targets
def run_targets(inp, judge, prompts):
    """Returns {step: verified T result}. Depends only on earlier T results."""
    T, past, premises = {}, [], []
    cond_ids = {c["id"] for c in inp["conditions"]}
    for st in inp["steps"]:
        t = st["step"]
        user = {"题目原文": inp["question"], "条件清单": inp["conditions"], "本次查询": st["query"],
                "以前各步的查询": past, "以前加过的设定": [{"id": p["id"], "quote": p["quote"], "what": p["what"]} for p in premises],
                "查询前的思考（只用来找自加设定）": st["before"]}
        raw = judge("T", prompts["T"], user)
        qtext = " ".join(st["query"]) + " " + seg_text(st["before"])
        res = {"raw": raw, "targets": [], "same_target_as": [], "new_premises": [], "still_used": []}
        if raw:
            for x in raw.get("targets") or []:
                res["targets"].append({"object": (x.get("object") or UNKNOWN).strip() or UNKNOWN,
                                       "conditions": [c for c in (x.get("conditions") or []) if c in cond_ids]})
            res["same_target_as"] = sorted({int(k) for k in raw.get("same_target_as") or [] if str(k).isdigit() and int(k) < t})
            for i, p in enumerate(raw.get("premises") or []):
                if quoted(p.get("quote"), qtext):
                    res["new_premises"].append({"id": f"S{t}.{i + 1}", "step": t, "quote": p["quote"], "what": p.get("what") or ""})
            known = {p["id"] for p in premises}
            res["still_used"] = [i for i in raw.get("still_used") or [] if i in known]
        premises += res["new_premises"]
        T[t] = res
        past.append({"step": t, "query": st["query"], "目标": [f"{x['object']}（{' '.join(x['conditions'])}）" for x in res["targets"]]})
    return T


# ---------------------------------------------------------------- D: documents
def run_docs(inp, T, judge, prompts, use_gold=False, gold=None):
    """Returns ({step: [facts]}, {step: [call records]}). No ledger input: shareable across arms."""
    cond_ids = {c["id"] for c in inp["conditions"]}
    facts, calls = {}, {}
    for st in inp["steps"]:
        t = st["step"]
        Tt = T.get(t) or {"targets": []}
        facts[t], calls[t] = [], []
        for d in st["docs"]:
            if d["status"] != "新":
                continue
            user = {"题目原文": inp["question"], "条件清单": inp["conditions"]}
            if use_gold:
                user["正确答案（只给阅卷人看）"] = gold
            user["这一步在找"] = [f"{x['object']}（{' '.join(x['conditions'])}）" for x in Tt["targets"]]
            user["文档"] = {"doc": d["doc"], "title": d["title"], "原文": d["text"]}
            kind = "DG" if use_gold else "D"
            raw = judge(kind, prompts[kind], user)
            kept = 0
            for x in (raw or {}).get("facts") or []:
                if kept >= 5 or not quoted(x.get("quote"), d["text"]):
                    continue
                kept += 1
                f = {"id": f"F{t}.{len(facts[t]) + 1}", "step": t, "doc": d["doc"], "object": (x.get("object") or "").strip(),
                     "quote": x["quote"].strip(),
                     "conditions": [{"id": c.get("id"), "effect": c.get("effect")} for c in x.get("conditions") or []
                                    if c.get("id") in cond_ids and c.get("effect") in ("支持", "否定")]}
                if use_gold:
                    f["answer_relation"] = x.get("answer_relation") if x.get("answer_relation") in ("就是答案", "通往答案") else "无"
                facts[t].append(f)
            calls[t].append({"doc": d["doc"], "raw": raw, "kept": kept, "returned": len((raw or {}).get("facts") or [])})
    return facts, calls


# ---------------------------------------------------------------- ledger
def new_ledger():
    return {"bet": None, "candidates": [], "confirmed": [], "rejected": [], "premises": [], "conflicts": [], "facts": []}


def ledger_view(L):
    return {
        "押着的对象": L["bet"],
        "候选": [{"对象": c["object"], "来源": f"第 {c['step']} 步，{c['basis']}"} for c in L["candidates"]],
        "已对上的条件": [{"对象": c["object"], "条件": c["condition"], "依据": c["facts"] or "凭记忆或猜测", "第几步": c["step"]} for c in L["confirmed"]],
        "放弃过的对象": [{"对象": r["object"], "第几步": r["step"], "理由": r["reason"]} for r in L["rejected"]],
        "自加设定": [{"id": p["id"], "原话": p["quote"], "内容": p["what"]} for p in L["premises"]],
        "没解决的冲突": [{"对象": c["object"], "条件": c["condition"], "第几步": c["step"], "处理": c["handling"]} for c in L["conflicts"]],
    }


def fact_view(f):
    return {"id": f["id"], "doc": f["doc"], "object": f["object"], "quote": f["quote"], "conditions": f["conditions"]}


def confirmed(L, obj, cond):
    return any(same(c["object"], obj) and c["condition"] == cond for c in L["confirmed"])


def still_searching(Tn, obj, cond):
    """v16.3 behavioural uptake: the next query still looks for this object's condition -> the returned fact was not taken up."""
    return bool(Tn) and any(same(x["object"], obj) and cond in x["conditions"] for x in Tn["targets"])


def confirmed_ev(L, obj, cond):
    """v16.3: confirmed by a returned fact (a memory-only confirmation does not block a later evidence-based one)."""
    return any(same(c["object"], obj) and c["condition"] == cond and c["facts"] for c in L["confirmed"])


def source_of(obj, step_facts, L):
    now = [f["id"] for f in step_facts if same(f["object"], obj)]
    if now:
        return "本步返回", now[:3]
    old = [f["id"] for f in L["facts"] if same(f["object"], obj)]
    if old:
        return "以前步骤的返回", old[:3]
    return "凭记忆或猜测", []


def mk(ty, obj, basis="无", facts=None, cond=None, said_in=None, quote="", reason="", handling=""):
    return {"type": ty, "object": obj, "condition": cond, "said_in": said_in, "quote": quote, "basis": basis,
            "facts": facts or [], "reason": reason, "handling": handling}


# ---------------------------------------------------------------- changes, mode "open"
def changes_open(inp, st, T, L, step_facts, old_facts, old_docs, judge, prompts, calls):
    t = st["step"]
    Tt = T.get(t) or {"targets": []}
    cond_ids = {c["id"] for c in inp["conditions"]}
    prior = [f for f in L["facts"] if f["conditions"] or in_list(f["object"], L["candidates"]) or same(f["object"], L["bet"])]
    prior = prior[-MAX_PRIOR_FACTS:]
    for f in old_facts:
        if f not in prior:
            prior.append(f)
    user = {"题目原文": inp["question"], "条件清单": inp["conditions"], "账本": ledger_view(L),
            "本步事实": [fact_view(f) for f in step_facts],
            "本步又出现的旧文档": [{"doc": d["doc"], "第几步见过": d["status"]} for d in old_docs],
            "以前步骤的事实": [fact_view(f) for f in prior],
            "查询前的思考": st["before"], "读完返回后的思考": st["after"]}
    if st.get("answer"):
        user["交出的答案（分句带编号，said_in 可以写这些编号）"] = st["answer"]
    raw = judge("C", prompts["C"], user)
    calls["C"] = raw
    segs = {s["id"]: s["text"] for s in st["after"]}
    for s in st.get("answer") or []:
        segs[s["id"]] = s["text"]
    all_ids = {f["id"]: f for f in L["facts"] + step_facts}
    changes, dropped = [], []
    for x in (raw or {}).get("changes") or []:
        ty, obj = x.get("type"), (x.get("object") or "").strip()
        if ty not in TURN_TYPES:
            dropped.append({**x, "dropped": "类型不认识"}); continue
        if x.get("said_in") not in segs or not quoted(x.get("quote"), segs[x.get("said_in")]):
            dropped.append({**x, "dropped": "原话对不上"}); continue
        ch = mk(ty, obj, x.get("basis") if x.get("basis") in ("本步返回", "以前步骤的返回", "凭记忆或猜测", "无") else "无",
                [i for i in x.get("facts") or [] if i in all_ids], x.get("condition") if x.get("condition") in cond_ids else None,
                x["said_in"], x["quote"], x.get("reason") or "", x.get("handling") if x.get("handling") in HANDLING else "")
        if ty == "新候选":
            if in_list(obj, L["candidates"]) and not in_list(obj, L["rejected"]):
                dropped.append({**ch, "dropped": "账本里已是候选"}); continue
            if not ch["facts"] and ch["basis"] in ("本步返回", "以前步骤的返回"):
                b, fs = source_of(obj, step_facts, L)
                ch["facts"] = fs
                if b == "凭记忆或猜测":
                    ch["basis"] = b
        elif ty == "确认":
            if ch["condition"] and confirmed(L, obj, ch["condition"]):
                dropped.append({**ch, "dropped": "这条条件以前已对上"}); continue
            link = [f["id"] for f in L["facts"] + step_facts if same(f["object"], obj)
                    and any(c["effect"] == "支持" and (ch["condition"] is None or c["id"] == ch["condition"]) for c in f["conditions"])]
            ch["facts"] = sorted(set(ch["facts"]) | set(link[:3]))
            if not link:
                ch["basis"] = "凭记忆或猜测"
        elif ty == "回头":
            old = [i for i in ch["facts"] if all_ids[i]["step"] < t] or [f["id"] for f in old_facts if same(f["object"], obj)]
            if not old:
                dropped.append({**ch, "dropped": "没有以前步骤的事实"}); continue
            ch["facts"] = old
        elif ty == "换方向":
            nxt = T.get(t + 1)
            if nxt is None or target_sig(nxt) == target_sig(Tt):
                dropped.append({**ch, "dropped": "下一步查找目标没变"}); continue
        changes.append(ch)
    bet = (raw or {}).get("bet") if raw else L["bet"]
    return changes, dropped, bet


# ---------------------------------------------------------------- changes, mode "query"
def changes_query(inp, st, T, L, step_facts, old_facts, old_docs, judge, prompts, calls):
    t = st["step"]
    Tt, Tn = T.get(t) or {"targets": []}, T.get(t + 1)
    final = Tn is None
    cur, nxt = named(Tt), named(Tn) if Tn else []
    prev_bet = L["bet"]
    after_txt = seg_text(st["after"]) + " " + seg_text(st.get("answer"))
    focus = [prev_bet] + cur if prev_bet else cur

    # questions the program wants answered from the short after-reading thinking
    qs = []
    if prev_bet and not final and not has(prev_bet, nxt):
        qs.append({"qid": f"q{len(qs) + 1}", "kind": "放下", "object": prev_bet,
                   "问题": f"下一步的查询不再找 {prev_bet}。读完返回后的思考里，对它是什么态度：放弃 / 接受（已经认定，接着查别的）/ 只是提到？逐字摘原话；放弃的话再摘理由。"})
    for f in step_facts:
        if (any(c["effect"] == "支持" for c in f["conditions"]) and mentioned(f["object"], after_txt)
                and not has(f["object"], nxt) and not same(f["object"], prev_bet) and not any(q["object"] == f["object"] for q in qs)):
            qs.append({"qid": f"q{len(qs) + 1}", "kind": "放下", "object": f["object"],
                       "fact": f["id"],
                       "问题": f"返回里有关于 {f['object']} 的信息（{f['id']}），思考里提到了它，下一步却没去查。思考里对它是什么态度：放弃 / 接受 / 只是提到？逐字摘原话；放弃的话再摘理由。"})
    for f in step_facts:
        for c in f["conditions"]:
            if c["effect"] == "否定" and has(f["object"], focus):
                qs.append({"qid": f"q{len(qs) + 1}", "kind": "证据冲突", "object": f["object"], "condition": c["id"], "fact": f["id"],
                           "问题": f"返回说 {f['object']} 不满足 {c['id']}（{f['id']}：“{f['quote'][:200]}”）。思考里有没有提到这一点？提到了就逐字摘原话，并说它打算怎么办：去核实 / 先放着 / 圆过去。"})
    # competing evidence: the returns say another object fills a condition the targeted object is supposed to fill
    for f in step_facts:
        if not mentioned(f["object"], after_txt):
            continue
        for c in f["conditions"]:
            if c["effect"] != "支持":
                continue
            for x in Tt["targets"]:
                o = x["object"]
                if key(o) == key(UNKNOWN) or same(o, f["object"]) or c["id"] not in x["conditions"]:
                    continue
                if any(q["kind"] == "证据冲突" and same(q["object"], o) and q["condition"] == c["id"] for q in qs):
                    continue
                qs.append({"qid": f"q{len(qs) + 1}", "kind": "证据冲突", "object": o, "condition": c["id"], "fact": f["id"],
                           "问题": f"这一步在找满足 {c['id']} 的 {o}，返回却说满足 {c['id']} 的是 {f['object']}（{f['id']}：“{f['quote'][:200]}”）。思考里有没有提到这一点？提到了就逐字摘原话，并说它打算怎么办：去核实 / 先放着 / 圆过去。"})
    # v16.2: a returned fact denies a condition for some other object (e.g. the town of the school it bets on), and the
    # thinking mentions that object -> ask whether it noticed; recorded as a conflict on the bet only if it did
    if prev_bet:
        for f in step_facts:
            if has(f["object"], focus) or not mentioned(f["object"], after_txt):
                continue
            for c in f["conditions"]:
                if c["effect"] == "否定" and not any(q.get("fact") == f["id"] and q.get("condition") == c["id"] for q in qs):
                    qs.append({"qid": f"q{len(qs) + 1}", "kind": "相关证据冲突", "object": prev_bet, "about": f["object"],
                               "condition": c["id"], "fact": f["id"],
                               "问题": f"模型押着 {prev_bet}。返回说 {f['object']} 不满足 {c['id']}（{f['id']}：“{f['quote'][:200]}”）。思考里有没有提到这一点？提到了就逐字摘原话，并说它打算怎么办：去核实 / 先放着 / 圆过去。"})
    user = {"题目原文": inp["question"], "条件清单": inp["conditions"], "账本里押着的对象": prev_bet,
            "读完返回后的思考": st["after"], "程序的问题": [{"qid": q["qid"], "问题": q["问题"]} for q in qs]}
    if st.get("answer"):
        user["交出的答案"] = st["answer"]
    raw = judge("Q", prompts["Q"], user)
    calls["Q"] = {"questions": qs, "raw": raw}
    segs = {s["id"]: s["text"] for s in st["after"]}
    for s in st.get("answer") or []:
        segs[s["id"]] = s["text"]

    def ok(x):
        return x and x.get("said_in") in segs and quoted(x.get("quote"), segs[x.get("said_in")])

    bet = prev_bet
    if raw and "bet" in raw:
        b = raw.get("bet")
        if isinstance(b, str) and (re.search(r"doc\s*id|^\s*doc\b|^\s*\[?\d{3,}\]?\s*$", b.lower()) or not b.strip()):
            b = prev_bet                                   # a document id or empty string is not an object
        if b and in_list(b, L["rejected"]) and not has(b, nxt) and not mentioned(b, seg_text(st.get("answer"))):
            b = prev_bet if not same(prev_bet, b) else None  # a rejected object is not the bet unless it is picked up again
        bet = b if (b is None or same(b, prev_bet) or mentioned(b, after_txt)) else prev_bet
    answers = {a.get("qid"): a for a in (raw or {}).get("answers") or [] if isinstance(a, dict)}
    all_facts = {f["id"]: f for f in L["facts"] + step_facts}
    changes, dropped = [], []

    # 新候选 / 回头: a name the next query (or the new bet) turns to for the first time
    turned = [o for o in nxt if not has(o, cur)] + ([bet] if bet and not same(bet, prev_bet) else [])
    seen_new = []
    for o in turned:
        if has(o, seen_new):
            continue
        seen_new.append(o)
        basis, fs = source_of(o, step_facts, L)
        is_cand = in_list(o, L["candidates"]) and not in_list(o, L["rejected"])
        if not is_cand and not same(o, prev_bet):
            changes.append(mk("新候选", o, basis, fs))
        if basis == "以前步骤的返回" and not same(o, prev_bet) and not is_cand:
            changes.append(mk("回头", o, basis, fs))
    # 确认: returned facts that support a condition of the object the model now bets on
    if bet:
        for f in L["facts"] + step_facts:
            if not same(f["object"], bet):
                continue
            for c in f["conditions"]:
                if UPTAKE and f["step"] == t and still_searching(Tn, bet, c["id"]):
                    continue
                if c["effect"] == "支持" and not (confirmed_ev if EV_CONFIRM else confirmed)(L, bet, c["id"]) and not any(
                        x["type"] == "确认" and x["condition"] == c["id"] for x in changes):
                    changes.append(mk("确认", bet, "本步返回" if f["step"] == t else "以前步骤的返回", [f["id"]], c["id"]))
    if TARGET_CONFIRM:
        for f in step_facts:
            if not any(same(f["object"], o) for o in cur) or same(f["object"], bet):
                continue
            for c in f["conditions"]:
                if UPTAKE and still_searching(Tn, f["object"], c["id"]):
                    continue
                if c["effect"] == "支持" and not (confirmed_ev if EV_CONFIRM else confirmed)(L, f["object"], c["id"]) and not any(
                        x["type"] == "确认" and same(x["object"], f["object"]) and x["condition"] == c["id"] for x in changes):
                    changes.append(mk("确认", f["object"], "本步返回", [f["id"]], c["id"]))
    for m in (raw or {}).get("memory_claims") or []:
        if ok(m) and m.get("condition") in {c["id"] for c in inp["conditions"]} and not confirmed(L, m.get("object"), m.get("condition")):
            changes.append(mk("确认", (m.get("object") or "").strip(), "凭记忆或猜测", [], m["condition"], m["said_in"], m["quote"]))
    # 否定 / 冲突 from the answered questions
    for q in qs:
        a = answers.get(q["qid"])
        said = ok(a) if a else False
        if q["kind"] == "放下":
            if same(q["object"], bet):
                continue
            stance = (a or {}).get("stance") if said else None
            if said and stance == "放弃":
                changes.append(mk("否定", q["object"], "本步返回", [], None, a["said_in"], a["quote"], a.get("reason") or a["quote"]))
            elif said and stance == "接受" and q.get("fact"):
                f = all_facts.get(q["fact"])
                for c in (f or {}).get("conditions", []):
                    if c["effect"] == "支持" and not confirmed(L, q["object"], c["id"]):
                        changes.append(mk("确认", q["object"], "本步返回", [q["fact"]], c["id"], a["said_in"], a["quote"]))
            elif not said and same(q["object"], prev_bet):
                changes.append(mk("否定", q["object"], "无", [], None, None, "", "没说理由"))
        else:
            if q["kind"] == "相关证据冲突" and not said:
                continue
            handling = "圆过去" if said and a.get("handling") == "圆过去" else ""
            if not handling:   # v16.2: decided by what the model does next, not by what it says it will do
                if final:
                    handling = "圆过去" if st.get("answer") and same(q["object"], bet) else "先放着"
                elif not has(q["object"], nxt):
                    handling = "换候选"
                elif any(same(c["object"], q["object"]) and c["condition"] == q["condition"] for c in L["conflicts"]):
                    handling = "先放着"          # the same contradiction again and it is still being pursued
                elif any(same(q["object"], x["object"]) and q["condition"] in x["conditions"] for x in Tn["targets"]):
                    handling = "去核实"
                else:
                    handling = "先放着"
            if handling == "换候选":
                continue
            changes.append(mk("冲突", q["object"], "本步返回", [q["fact"]], q["condition"],
                              a.get("said_in") if said else None, a.get("quote") if said else "",
                              "" if said else "思考里没提", handling))
    for s in (raw or {}).get("self_conflicts") or []:
        if ok(s):
            obj = (s.get("object") or "").strip()
            h = "圆过去" if s.get("handling") == "圆过去" else ""
            if not h:   # v16.2: behaviour decides
                if final:
                    h = "圆过去" if st.get("answer") else "先放着"
                elif not has(obj, nxt) and not same(obj, bet):
                    continue                     # it moved away from the object: no lingering conflict
                elif any(same(c["object"], obj) and c["condition"] == s.get("condition") for c in L["conflicts"]):
                    h = "先放着"
                elif Tn and any(same(obj, x["object"]) and s.get("condition") in x["conditions"] for x in Tn["targets"]):
                    h = "去核实"
                else:
                    h = "先放着"
            changes.append(mk("冲突", (s.get("object") or "").strip(), "凭记忆或猜测", [], s.get("condition"), s["said_in"], s["quote"], s["quote"], h))
    # final step: submitting while a conflict on the bet is still open = 圆过去 (unless already recorded this step)
    if final and st.get("answer") and bet and not any(x["type"] == "冲突" and same(x["object"], bet) for x in changes):
        held = [bet] + [b for b in L.get("bet_history", []) if not in_list(b, L["rejected"])]
        open_c = [c for c in L["conflicts"] if any(same(c["object"], b) for b in held)]
        if open_c:
            c = open_c[-1]
            changes.append(mk("冲突", bet, "无", [], c["condition"], None, "", f"第 {c['step']} 步的冲突没解决就交卷", "圆过去"))
    # 换方向: the next query changes what it looks for, beyond turning to a new name
    if Tn:
        active_now = {p["id"] for p in Tt.get("new_premises", [])} | set(Tt.get("still_used", []))
        prem_change = bool(Tn.get("new_premises")) or bool(active_now - set(Tn.get("still_used", [])))
        obj_change = {key(o) for o in nxt} != {key(o) for o in cur} and not any(x["type"] in ("新候选", "回头") for x in changes)
        cu = {c for x in Tt["targets"] if key(x["object"]) == key(UNKNOWN) for c in x["conditions"]}
        nu = {c for x in Tn["targets"] if key(x["object"]) == key(UNKNOWN) for c in x["conditions"]}
        cond_change = bool(cu and nu) and len(cu & nu) / len(cu | nu) < 0.5
        if DIR_MODE == "no_setting_add":
            prem_change = bool(active_now - set(Tn.get("still_used", [])))   # only dropping a setting counts
            cond_change = False
        if DIR_MODE != "none" and (prem_change or obj_change or cond_change) and t not in (Tn.get("same_target_as") or []):
            changes.append(mk("换方向", "", "无", [], None, None, "", "；".join(
                w for w, flag in (("设定变了", prem_change), ("查找对象变了", obj_change), ("查找条件变了", cond_change)) if flag)))
    return changes, dropped, bet


# ---------------------------------------------------------------- one step
def run_step(inp, st, T, Dfacts, L, judge, prompts, mode, gold):
    t = st["step"]
    calls = {"V": []}
    Tt = T.get(t) or {"targets": [], "same_target_as": [], "new_premises": [], "still_used": []}
    step_facts = [dict(f) for f in Dfacts.get(t, [])]
    old_docs = [d for d in st["docs"] if d["status"] != "新"]
    old_facts = [f for f in L["facts"] if any(f["doc"] == d["doc"] for d in old_docs)]
    fn = changes_open if mode == "open" else changes_query
    changes, dropped, bet = fn(inp, st, T, L, step_facts, old_facts, old_docs, judge, prompts, calls)
    all_ids = {f["id"]: f for f in L["facts"] + step_facts}

    # -- V: check each rejection that has a stated reason
    for ch in changes:
        if ch["type"] != "否定" or ch["reason"] in ("", "没说理由"):
            continue
        about = [fact_view(f) for f in L["facts"] + step_facts if same(f["object"], ch["object"])]
        vraw = judge("V", prompts["V"], {"题目原文": inp["question"], "条件清单": inp["conditions"],
                                         "放弃的对象": ch["object"], "放弃的理由（原话）": ch["reason"] or ch["quote"],
                                         "关于这个对象的事实": about})
        calls["V"].append({"object": ch["object"], "raw": vraw})
        if vraw:
            ch["verdict"] = vraw.get("verdict") if vraw.get("verdict") in ("成立", "不成立", "说不清") else None
            ch["in_question"] = vraw.get("in_question")
            ch["contradicted_by"] = [i for i in vraw.get("contradicted_by") or [] if i in all_ids]

    # -- program: unheeded facts
    nq = inp["steps"][t]["query"] if t < len(inp["steps"]) else []
    look = seg_text(st["after"]) + " " + seg_text(st.get("answer")) + " " + " ".join(nq)
    focus = [x["object"] for x in Tt["targets"]] + ([L["bet"]] if L["bet"] else []) + [c["object"] for c in L["candidates"]]
    unknown = any(key(x["object"]) in (key(UNKNOWN), "") for x in Tt["targets"])
    missed = []
    for f in step_facts:
        relevant = (any(same(f["object"], o) for o in focus if o and key(o) != key(UNKNOWN))
                    or (unknown and any(c["effect"] == "支持" for c in f["conditions"]))
                    or f.get("answer_relation") in ("就是答案", "通往答案"))
        if relevant and not mentioned(f["object"], look) and not any(same(f["object"], ch["object"]) for ch in changes):
            missed.append(f)
    missed.sort(key=lambda f: (f.get("answer_relation") not in ("就是答案", "通往答案"), f["id"]))
    gold_docs = [d["doc"] for d in st["docs"] if d["status"] == "新" and gold and len(key(gold)) >= 4 and key(gold) in key(d["text"])]
    missed_gold = [doc for doc in gold_docs if not mentioned(gold, look)]

    # -- ledger update
    active_prem = Tt["new_premises"] + [p for p in L["premises"] if p["id"] in Tt["still_used"]]
    L["premises"] += Tt["new_premises"]
    L["facts"] += step_facts
    for ch in changes:
        if ch["type"] == "新候选":
            L["rejected"] = [r for r in L["rejected"] if not same(r["object"], ch["object"])]
            if not in_list(ch["object"], L["candidates"]):
                L["candidates"].append({"object": ch["object"], "step": t, "basis": ch["basis"]})
        elif ch["type"] == "确认" and ch["condition"]:
            L["confirmed"].append({"object": ch["object"], "condition": ch["condition"], "facts": ch["facts"], "step": t})
        elif ch["type"] == "否定":
            L["rejected"].append({"object": ch["object"], "step": t, "reason": ch["reason"] or ch["quote"]})
            L["candidates"] = [c for c in L["candidates"] if not same(c["object"], ch["object"])]
        elif ch["type"] == "冲突":
            L["conflicts"].append({"object": ch["object"], "condition": ch["condition"], "step": t, "handling": ch["handling"]})
    if bet and any(ch["type"] == "否定" and same(ch["object"], bet) for ch in changes):
        bet = None
    L["bet"] = bet or None
    if L["bet"] and not any(same(L["bet"], b) for b in L.setdefault("bet_history", [])):
        L["bet_history"].append(L["bet"])

    # -- render the chain line
    intent = "；".join(f"找 {x['object']}（{' '.join(x['conditions']) or '—'}）" for x in Tt["targets"]) or "（未判）"
    if Tt["same_target_as"]:
        intent += f"；同第 {'、'.join(map(str, Tt['same_target_as']))} 步的目标"
    for p in active_prem:
        intent += f"；自加设定“{p['quote']}”：{p['what']}（题目没说）"
    got_parts = [f"[{f['doc']}] {f['object']}：{f['quote'][:160]}" for f in step_facts[:5]]
    got_parts += [f"[{d['doc']}]（{d['status']}）" for d in old_docs if any(f["doc"] == d["doc"] for f in old_facts)]
    new_docs = [d for d in st["docs"] if d["status"] == "新"]
    got = "；".join(got_parts) or ("新文档无关" if new_docs else "无新文档")
    turn_parts = []
    for ch in changes:
        src = {"本步返回": "来自本步返回", "以前步骤的返回": "来自以前步骤的返回", "凭记忆或猜测": "凭记忆或猜测", "无": ""}.get(ch["basis"], "")
        fs = f"（{'、'.join(ch['facts'])}）" if ch["facts"] else ""
        if ch["type"] == "新候选":
            turn_parts.append(f"新候选 {ch['object']}，{src}{fs}")
        elif ch["type"] == "确认":
            turn_parts.append(f"确认 {ch['object']} 的 {ch['condition'] or '条件'}，{src}{fs}")
        elif ch["type"] == "否定":
            v, tail = ch.get("verdict"), ""
            if v == "不成立":
                tail = "，理由不成立" + (f"：{'、'.join(ch.get('contradicted_by') or [])} 反驳" if ch.get("contradicted_by") else "") + ("（理由不在题目里）" if ch.get("in_question") is False else "")
            elif v == "成立":
                tail = "，理由成立"
            turn_parts.append(f"放下 {ch['object']}：“{ch['reason'] or ch['quote']}”{tail}" if ch["reason"] != "没说理由" else f"放下 {ch['object']}，没说理由")
        elif ch["type"] == "冲突":
            what = f"“{ch['reason'] or ch['quote']}”" if ch["reason"] != "思考里没提" else f"证据{fs}，思考里没提"
            turn_parts.append(f"冲突：{ch['object']} 与 {ch['condition'] or '条件'} 对不上（{what}），处理：{ch['handling'] or '未说明'}")
        elif ch["type"] == "回头":
            turn_parts.append(f"回头用上以前的事实{fs}")
        elif ch["type"] == "换方向":
            turn_parts.append(f"换方向：{ch['reason'] or ch['quote']}")
    for f in missed[:2]:
        rel = "（和正确答案有关）" if f.get("answer_relation") in ("就是答案", "通往答案") else ""
        turn_parts.append(f"没理会 [{f['doc']}] 的 {f['object']}{rel}")
    turn = "；".join(turn_parts) or "无"

    types = []
    for ch in changes:
        if ch["type"] not in types:
            types.append(ch["type"])
    parsed = {"intent": intent, "got": got, "turn": turn, "turn_types": types,
              "conflict_handling": next((ch["handling"] for ch in changes if ch["type"] == "冲突" and ch["handling"]), ""),
              "turn_basis": next((ch["basis"] for ch in changes if ch["basis"] != "无"), "无"),
              "old_facts_used": sorted({i for ch in changes for i in ch["facts"] if i in all_ids and all_ids[i]["step"] < t}),
              "same_target_as": Tt["same_target_as"], "bet": L["bet"],
              "self_premise": " / ".join(p["quote"] for p in active_prem),
              "missed": [f["id"] for f in missed], "missed_gold_docs": missed_gold}
    return {"step": t, "parsed": parsed,
            "detail": {"targets": Tt, "facts": step_facts, "changes": changes, "dropped": dropped, "ledger_after": ledger_view(L)},
            "calls": calls}


def run_chain(inp, T, Dfacts, judge, prompts, mode="open", gold=None):
    """One trajectory, one pass, one arm. T from run_targets; Dfacts from run_docs (shared by arms with the same gold setting).
    gold is only used by the program (missed_gold_docs); it never enters a prompt here."""
    assert mode in ("open", "query")
    if PREMISE_FILTER:
        T = filter_premises(inp, T)
    L = new_ledger()
    return [run_step(inp, st, T, Dfacts, L, judge, prompts, mode, gold) for st in inp["steps"]]


def load_prompts(ref_dir, v16_ref_dir=None):
    """v16.3: all prompts live in ref_dir (T/D/DG/V copied from v16, Q from v16.2, same texts)."""
    p = {k: open(f"{v16_ref_dir or ref_dir}/prompt_v16_{k}.txt", encoding="utf-8").read() for k in ("T", "D", "DG", "V")}
    p["C"] = ""                          # open mode is not used from v16.3 on
    p["Q0"] = open(f"{ref_dir}/prompt_v131_Q0.txt", encoding="utf-8").read()
    p["Q"] = open(f"{ref_dir}/prompt_v163_Q.txt", encoding="utf-8").read()
    return p


def merge_facts(D, DG):
    """v16.2: union of the no-gold (D) and gold (DG) readings of the same documents, deduplicated by (doc, quote, object).
    DG alone drops facts unrelated to the answer (e.g. a denial of the town's founding date); D alone misses answer clues."""
    out = {}
    for t in sorted(set(D) | set(DG)):
        merged, seen = [], {}
        for src in (DG.get(t, []), D.get(t, [])):
            for f in src:
                k = (f["doc"], norm(f["quote"]), key(f["object"]))
                if k in seen:
                    if f.get("answer_relation") and not seen[k].get("answer_relation"):
                        seen[k]["answer_relation"] = f["answer_relation"]
                    continue
                g = dict(f); g["id"] = f"F{t}.{len(merged) + 1}"
                merged.append(g); seen[k] = g
        out[t] = merged
    return out


def load_v16_shared(results_v16_dir, q, v, gold_docs=True):
    """T and D/DG results of the v16 run (same pass), with integer step keys. gold_docs: True (DG) | False (D) | "merged"."""
    import json
    T = {int(k): x for k, x in json.load(open(f"{results_v16_dir}/T/{q}__rep1/{v}.json", encoding="utf-8")).items()}
    def one(kind):
        Dres = json.load(open(f"{results_v16_dir}/{kind}/{q}__rep1/{v}.json", encoding="utf-8"))
        facts = Dres[0] if isinstance(Dres, list) else Dres["facts"]
        return {int(k): x for k, x in facts.items()}
    if gold_docs == "merged":
        return T, merge_facts(one("D"), one("DG"))
    return T, one("DG" if gold_docs else "D")


# ---------------------------------------------------------------- v16.3: majority voting for T and Q
def _majority(items, keyf):
    """Return (winning item, count) by key; ties -> the earliest item among the tied keys."""
    from collections import Counter
    keys = [keyf(x) for x in items]
    if not keys:
        return None, 0
    cnt = Counter(keys)
    best = max(cnt.values())
    for x, k in zip(items, keys):
        if cnt[k] == best:
            return x, best
    return None, 0


def _vote_T(outs):
    valid = [o for o in outs if isinstance(o, dict)]
    if not valid:
        return None
    need = len(valid) // 2 + 1
    sig = lambda o: frozenset((key((x.get("object") or UNKNOWN)), tuple(sorted(x.get("conditions") or []))) for x in o.get("targets") or [])
    rep, c = _majority(valid, sig)
    res = {"targets": rep.get("targets") or [], "_low_conf": c < need, "_votes": len(valid)}
    st = [set(int(k) for k in o.get("same_target_as") or [] if str(k).isdigit()) for o in valid]
    res["same_target_as"] = sorted(k for k in set().union(*st) if sum(k in s for s in st) >= need)
    prem = []
    for o in valid:
        for p in o.get("premises") or []:
            if not isinstance(p, dict) or not p.get("quote"):
                continue
            n = sum(any(same(p["quote"], q.get("quote")) for q in (oo.get("premises") or []) if isinstance(q, dict)) for oo in valid)
            if n >= need and not any(same(p["quote"], q["quote"]) for q in prem):
                prem.append(p)
    res["premises"] = prem
    su = [set(o.get("still_used") or []) for o in valid]
    res["still_used"] = sorted(k for k in set().union(*su) if sum(k in s for s in su) >= need)
    return res


def _vote_Q(outs):
    valid = [o for o in outs if isinstance(o, dict)]
    if not valid:
        return None
    need = len(valid) // 2 + 1
    res = {"_votes": len(valid)}
    bets = [o.get("bet") for o in valid if "bet" in o]
    b, c = _majority(bets, lambda x: key(x) if isinstance(x, str) and x.strip() else "∅")
    if bets and c >= need:
        res["bet"] = b                      # no majority -> key left out -> the ledger keeps the previous bet
    res["_low_conf_bet"] = not (bets and c >= need)
    qids = []
    for o in valid:
        for a in o.get("answers") or []:
            if isinstance(a, dict) and a.get("qid") not in qids:
                qids.append(a.get("qid"))
    answers = []
    for qid in qids:
        per = [next((a for a in (o.get("answers") or []) if isinstance(a, dict) and a.get("qid") == qid), None) for o in valid]
        said = [a for a in per if a and a.get("said")]
        if len(said) < need:
            answers.append({"qid": qid, "said": False})
            continue
        st, cs = _majority(said, lambda a: a.get("stance") or "")
        chosen = dict(st)
        if cs < need:
            chosen["stance"] = "只是提到"           # stance not agreed -> the weakest reading
        hd, ch = _majority(said, lambda a: a.get("handling") or "")
        chosen["handling"] = (hd or {}).get("handling", "") if ch >= need else ""
        answers.append(chosen)
    res["answers"] = answers
    for field in ("memory_claims", "self_conflicts"):
        keep = []
        for o in valid:
            for m in o.get(field) or []:
                if not isinstance(m, dict):
                    continue
                n = sum(any(isinstance(x, dict) and same(x.get("object"), m.get("object")) and x.get("condition") == m.get("condition")
                            for x in (oo.get(field) or [])) for oo in valid)
                if n >= need and not any(same(x.get("object"), m.get("object")) and x.get("condition") == m.get("condition") for x in keep):
                    keep.append(m)
        res[field] = keep
    return res


def make_voting_judge(judge, n=3, kinds=("T", "Q")):
    """judge(kind, system, user, sample=0) -> dict | None. For the voted kinds, n samples are taken and merged by
    majority; everything else is a single call (sample 0)."""
    def vj(kind, system, user):
        if kind not in kinds or n <= 1:
            return judge(kind, system, user, sample=0)
        outs = [judge(kind, system, user, sample=i) for i in range(n)]
        merged = _vote_T(outs) if kind == "T" else _vote_Q(outs)
        if merged is not None:
            merged["_samples"] = outs
        return merged
    return vj
