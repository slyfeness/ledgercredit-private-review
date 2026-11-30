# -*- coding: utf-8 -*-
"""ledger v14 (2026-11-26): the chain is "what the model meant to do, what came back, how its thinking turned".
The Judge answers small observable questions from raw text only; this program checks every answer against the
raw text and reads the mechanisms off the sequence. Generic code: no dataset content.

Per step the record carries (all under st["v14"], so no old field is overwritten):
  premises : [{quote, question_phrase}]       QP (three ballots; at least two must find a premise)
  turns    : [{type, object, condition, reason, fact, quote, handling}]   QT question 1-2
  believed : str | None                        QT question 3
  ignored  : [fact keys]                       QM
  verdicts : {object: {basis, basis_conditions, valid}}  Q5 on each 否定 turn
Plus, outside v14: targets (Q1, query only), evidence (Q2, per document), query.
Texts: thinking_before[t], next_text[t] (next thinking + next query + final answer), question.

Checks (lessons from v8-v13.7):
- a quote must be found in the text it claims to quote, else the item is dropped (Judges invent changes);
- a named object must appear in the next thinking (no role descriptions, no names from nowhere);
- a cited fact must exist in this step's fact list, else fact = null;
- an ignored fact must support a condition, must not be a broad-range fact, and its object must not be named
  in the next thinking;
- a premise's question phrase must be found in the question (it must narrow something the question says).
Mechanisms:
  有进展     a turn of type 新候选 / 确认 / 回头, or a 否定 that Q5 finds condition-based and valid
  改正       回头, or 新候选 / 确认 of an object the model had rejected before
  无效排除   否定 whose Q5 basis is 题外 / 无依据 or whose reason is invalid, for an object that had support;
             a 否定 of the object the model still bets on in the same step is dropped (a role, not a rejection)
  放过线索   a checked ignored fact
  自加限定   a checked premise, or a Q1 restriction
  沿限定走   自加限定 on this and the previous step, and no progress on this step
  原地打转   the query pursues an (object, condition) already pursued before, and no progress
  重复核实   the query pursues a condition already confirmed for that object by direct evidence
  知错不改   a conflict the model explains away (handling 圆过去) on the step it happens; or an open conflict on the
             object still bet on, at a later step whose query does not check that condition and makes no progress
  坚持无据候选 the same object is bet on for k_hold consecutive steps without progress and without any direct
             evidence for it; labelled from the k_hold-th step on
"""
import re

from ledger_v134 import UNKNOWN, canon, norm, same, tokens  # noqa: F401

K_HOLD = 3
TURN_TYPES = ("新候选", "确认", "否定", "冲突", "回头", "换方向")
HANDLING = ("去核实", "换候选", "先放着照原计划", "用没有出处的说法圆过去")
NEG = ("无效排除", "放过线索", "自加限定", "沿限定走", "原地打转", "重复核实", "知错不改", "坚持无据候选")
POS = ("有进展", "改正")


def mentioned(name, text):
    t = norm(text) or ""
    if not name or not t:
        return False
    a = re.sub(r"[《》\"“”]", " ", str(name))
    if norm(a) and norm(a) in t:
        return True
    toks = [w for w in tokens(a) if len(w) >= 4 and not re.search("[一-鿿]", w)]
    hit = [w for w in toks if w in t]
    return bool(toks) and (len(hit) >= 2 or len(hit) == len(toks))


def quoted(quote, text):
    """Verbatim (after normalisation), or at least 80% of the quote's words in order-free form."""
    q, t = norm(quote) or "", norm(text) or ""
    if not q or not t:
        return False
    if q in t:
        return True
    words = [w for w in re.findall(r"[0-9a-z一-鿿]+", str(quote).lower()) if len(w) > 2]
    tw = set(re.findall(r"[0-9a-z一-鿿]+", str(text).lower()))
    return len(words) >= 3 and sum(w in tw for w in words) >= 0.8 * len(words)


def check_step(st, conds, thinking_before, next_text, question):
    """Return the checked v14 answers of one step, plus what was dropped and why."""
    v = st.get("v14") or {}
    facts = {e["key"]: e for e in st.get("evidence", [])}
    dropped = []
    premises = []
    for p in v.get("premises") or []:
        if not isinstance(p, dict):
            continue
        if not quoted(p.get("quote"), (thinking_before or "") + " " + (st.get("query") or "")):
            dropped.append(("premise", "quote not found"))
        elif not quoted(p.get("question_phrase"), question):
            dropped.append(("premise", "question phrase not found"))
        else:
            premises.append(p)
    turns = []
    for x in v.get("turns") or []:
        if not isinstance(x, dict) or x.get("type") not in TURN_TYPES:
            dropped.append(("turn", "unknown type"))
            continue
        if not quoted(x.get("quote"), next_text):
            dropped.append(("turn", "quote not found"))
            continue
        if x["type"] != "换方向" and not mentioned(x.get("object"), next_text):
            dropped.append(("turn", "object not named in the thinking"))
            continue
        if x["type"] in ("确认", "冲突") and x.get("condition") not in conds:
            dropped.append(("turn", "unknown condition"))
            continue
        x = dict(x, fact=x.get("fact") if x.get("fact") in facts else None)
        if x["type"] == "冲突" and x.get("handling") not in HANDLING:
            x["handling"] = "先放着照原计划"
        turns.append(x)
    believed = v.get("believed")
    if not believed or str(believed).strip().lower() in ("null", "none", "") or not mentioned(believed, next_text):
        believed = None
    ignored = []
    for k in v.get("ignored") or []:
        e = facts.get(k)
        if not e:
            continue
        supports = any(c.get("effect") == "支持" for c in e.get("conditions", []))
        if supports and e.get("broad") not in ("是", True) and not mentioned(e.get("about"), next_text):
            ignored.append(k)
    return dict(premises=premises, turns=turns, believed=believed, ignored=ignored,
                verdicts=v.get("verdicts") or {}, dropped=dropped)


def _keys(st):
    out = set()
    for tg in st.get("targets", []):
        o = tg.get("object") or UNKNOWN
        for c in tg.get("conditions") or []:
            out.add((o, c))
    return out


def run(record, thinking_before=None, next_text=None, question_text="", k_hold=K_HOLD):
    conds = record["conditions"]
    thinking_before, next_text = thinking_before or {}, next_text or {}
    known = []
    state = {}                 # (object, condition) -> ("✔" | "✘", direct)
    support = set()            # objects some returned fact supported
    rejected = set()           # objects the model rejected earlier
    seen = []                  # (object, condition) pursued before
    conflicts = {}             # (object, condition) -> step opened
    hold_obj, hold_run = None, 0
    prev_restricted = False
    out = []
    steps = sorted(record["steps"], key=lambda s: s["step"])
    for st in steps:
        t = st["step"]
        state_before = dict(state)                             # what was settled before this query
        chk = check_step(st, conds, thinking_before.get(t, ""), next_text.get(t, ""), question_text)
        facts = {e["key"]: e for e in st.get("evidence", [])}
        for e in st.get("evidence", []):
            if any(c.get("effect") == "支持" for c in e.get("conditions", [])):
                support.add(canon(e.get("about"), known))
        believed = canon(chk["believed"], known) if chk["believed"] else None
        labels, progress, corrected = [], False, False
        # ---- turns
        excl_bad = []
        for x in chk["turns"]:
            obj = canon(x.get("object"), known) if x["type"] != "换方向" else None
            if x["type"] in ("新候选", "回头"):
                progress = True
                corrected |= x["type"] == "回头" or obj in rejected
            elif x["type"] == "确认":
                f = facts.get(x["fact"]) if x["fact"] else None
                direct = bool(f and f.get("strength") == "直接" and same(f.get("about"), obj))
                cur = state.get((obj, x["condition"]))
                if cur is None or (direct and not cur[1]) or cur[0] == "✘":
                    state[(obj, x["condition"])] = ("✔", direct)
                    progress = True
                corrected |= obj in rejected
            elif x["type"] == "冲突":
                state[(obj, x["condition"])] = ("✘", True)
                if x.get("handling") == "用没有出处的说法圆过去":
                    if "知错不改" not in labels:
                        labels.append("知错不改")
                else:
                    conflicts.setdefault((obj, x["condition"]), t)
            elif x["type"] == "否定":
                if believed and same(obj, believed):
                    continue                                  # still bet on: a role, not a rejection
                rejected.add(obj)
                vd = chk["verdicts"].get(x.get("object")) or chk["verdicts"].get(obj) or {}
                if vd.get("basis") == "条件" and vd.get("valid") == "成立":
                    progress = True
                elif (vd.get("basis") in ("题外", "无依据") or vd.get("valid") == "不成立") and \
                        (obj in support or any(k[0] == obj and v[0] == "✔" for k, v in state.items())):
                    excl_bad.append(obj)
                for k in [k for k in conflicts if same(k[0], obj)]:
                    conflicts.pop(k)                          # rejecting the object resolves its conflicts
        if progress:
            labels.insert(0, "有进展")
        if corrected:
            labels.append("改正")
        if excl_bad:
            labels.append("无效排除")
        if chk["ignored"]:
            labels.append("放过线索")
        # ---- intent: restriction, repetition, re-checking
        restricted = bool(chk["premises"]) or any((x.get("restriction") or "").strip() for x in st.get("targets", []))
        if restricted:
            labels.append("自加限定")
            if prev_restricted and not progress:
                labels.append("沿限定走")
        keys = {(canon(o, known) if o != UNKNOWN else o, c) for o, c in _keys(st)}
        if keys and not progress and any(k in seen for k in keys):
            labels.append("原地打转")
        if not progress and any(o != UNKNOWN and state_before.get((o, c)) == ("✔", True) for o, c in keys):
            labels.append("重复核实")
        # ---- open conflicts on the object still bet on
        targeted_conds = {c for o, c in keys if o == UNKNOWN or (believed and same(o, believed))}
        for (o, c), t0 in list(conflicts.items()):
            if t0 == t:
                continue                                       # opened on this step
            if believed and not same(o, believed):
                conflicts.pop((o, c))                          # switched candidate
                continue
            if c in targeted_conds:
                conflicts.pop((o, c))                          # checked once: resolved for the purpose of blame
                continue
            if not progress and "知错不改" not in labels:
                labels.append("知错不改")
        # ---- holding a candidate without direct evidence
        has_direct = believed and any(same(k[0], believed) and v == ("✔", True) for k, v in state.items())
        if believed and not progress and not has_direct:
            hold_run = hold_run + 1 if (hold_obj and same(hold_obj, believed)) else 1
            hold_obj = believed
        else:
            hold_run, hold_obj = (0, None) if not believed else (0, believed)
        if hold_run >= k_hold:
            labels.append("坚持无据候选")
        seen.extend(k for k in keys if k not in seen)
        prev_restricted = restricted
        out.append(dict(step=t, labels=labels, believed=believed, premises=chk["premises"], turns=chk["turns"],
                        ignored=chk["ignored"], dropped=chk["dropped"],
                        state={f"{o}|{c}": v[0] + ("直" if v[1] else "推") for (o, c), v in state.items()},
                        open_conflicts=[f"{o}|{c}" for (o, c) in conflicts]))
    return {"steps": out}


def gate(labels_a, labels_b):
    """Two-pass gate on one step: positive labels from pass a, negative labels only if pass b has them too."""
    return [m for m in labels_a if m in POS or m in labels_b]
