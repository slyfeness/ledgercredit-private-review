"""Pure steps used by the v21.2 replay variants."""
from dataclasses import dataclass
from itertools import permutations
import re

import ledger_v201 as base

GENERIC_NAME = set(("prince princess king queen dr mr mrs ms saint st house university college city new "
                    "the of and de la le von van district county state province company inc ltd").split())
NUMBER = r"[+-]?(?:[0-9]+(?:[,.][0-9]+)*|\.[0-9]+)"
QUANTITY = re.compile(rf"{NUMBER}\s*(?:%|percent|hundred|thousand|million|billion|trillion|万|亿)?")
DATE = re.compile(r"[0-9]{1,4}(?:[-/.年月][0-9]{1,4}){1,2}日?")


@dataclass(frozen=True)
class RuleSet:
    wider_o1: bool = False
    repeat_window: bool = False
    numeric_answer: bool = False
    revised: bool = False
    behavioral: bool = False
    structural: bool = False
    m21: bool = False
    m22: bool = False
    m222: bool = False


def name_match(a,b):
    if base.same(a,b):
        return True
    left=set(base.words(a))-GENERIC_NAME
    right=set(base.words(b))-GENERIC_NAME
    if not (left and right and (left <= right or right <= left)):
        return False
    if base.phrase_in(a,b) or base.phrase_in(b,a):
        return True
    small,big=(left,right) if len(left)<=len(right) else (right,left)
    return len(small)*2>=len(big)


def answer_targets(intent, role):
    return [t["object"] for t in intent["targets"] if t["role"]==role and base.usable(t["object"])]


def behavior_bet(intent,q,prior,role,linked):
    candidates=[obj for obj in answer_targets(intent,role) if not linked(obj)]
    if candidates:
        if any(name_match(obj,prior) for obj in candidates):
            return prior
        return next((obj for obj in candidates if name_match(obj,q["bet"])),candidates[0])
    if base.usable(q["bet"]):
        return q["bet"]
    if any(d["action"]=="采纳" and name_match(d["entity"],prior) for d in q["discussed"]):
        return prior
    return None


def thinking_sentences(segments):
    return [s["text"] for segment in segments for s in base.document_sentences(segment["text"])]


def evidence_words(text,stop,*,names=(),stem=False):
    banned=set(re.findall(r"[a-z]+",base.norm(" ".join(names))))|stop
    out=set()
    for word in re.findall(r"[a-z]+|[0-9]+",base.norm(text)):
        if word in banned:
            continue
        if len(word)>=4 and word.isalpha():
            out.add(word[:5] if stem else word)
        elif not stem and word.isdigit() and len(word)>=2:
            out.add(word)
    return out


def allows_citation(sentences,entity,fact,stop,*,discussed=()):
    letters=[ch for ch in fact["quote"] if ch.isalpha()]
    if not letters or sum(ch.isascii() for ch in letters)*10<len(letters)*9:
        return True
    names=(entity,fact["object"],*discussed)
    keywords=evidence_words(fact["quote"],stop,names=names)
    return any(not base.MISSING.search(base.norm(s)) and keywords & evidence_words(s,stop,names=names)
               for s in sentences)


def continued_next(obj,intent,submitted):
    if intent is None:
        return False
    if intent["queries"]:
        return (any(name_match(obj,t["object"]) for t in intent["targets"]) or
                base.phrase_in(obj," ".join(intent["queries"])))
    text=" ".join(s["text"] for s in submitted)
    return base.phrase_in(obj,text) or name_match(obj,text)


def verify_exclusion(raw,reason,conditions,obj_roles,stop):
    verdict=raw.get("verdict")
    verdict=verdict if verdict in ("成立","不成立","说不清") else "说不清"
    in_question=raw.get("in_question")
    in_question=in_question if type(in_question) is bool else None
    cid=raw.get("condition_id")
    quote=raw.get("condition_quote")
    selected=conditions.get(cid) if isinstance(cid,str) else None
    decision=dict(verdict=verdict,in_question=in_question,criterion=raw.get("criterion"),
                  condition_id=cid,condition_quote=quote,v_quote_overlap=None,
                  v_quote_mismatch=False,v_role_mismatch=False)
    if raw.get("_fallback"):
        return decision|dict(verdict="说不清",in_question=None)
    if not isinstance(reason,str) or not reason.strip():
        return decision
    terms=evidence_words(quote,stop)
    if terms:
        have=evidence_words(selected["text"],stop) if selected else set()
    else:
        terms={w for w in base.words(quote) if len(w)>=2 and w not in stop}
        have={w for w in base.words(selected["text"]) if len(w)>=2 and w not in stop} if selected else set()
    overlap=len(terms&have)/len(terms) if terms else 0.0
    quote_bad=selected is None or overlap<.5
    return decision|dict(v_quote_overlap=overlap,v_quote_mismatch=quote_bad,
                          in_question=False if quote_bad else in_question)


def missing_cue(fact, sentences, condition_text, stop, *, include_answer_cond=True):
    names=(fact["object"],)
    support=[condition_text[c["id"]] for c in fact["conditions"]
             if c["effect"]=="支持" and c["id"] in condition_text and
             (include_answer_cond or c["id"]!="A")]
    terms=evidence_words(" ".join([fact["quote"],*support]),stop,names=names,stem=True)
    return any(base.MISSING.search(base.norm(s)) and terms & evidence_words(s,stop,names=names,stem=True)
               for s in sentences)


def numeric_reference(value):
    values = value if isinstance(value,list) else [value]
    return bool(values) and all(isinstance(text,str) and (
        QUANTITY.fullmatch(base.norm(text)) or DATE.fullmatch(re.sub(r"\s+","",base.norm(text))))
        for text in values)


def answer_seen(ref,rows):
    if not ref or numeric_reference(ref):
        return False
    aliases=[a.strip() for a in (ref if isinstance(ref,list) else [ref])
             if isinstance(a,str) and len(a.strip())>=4 and any(ch.isalpha() for ch in a)]
    joined=" ".join(text for row in rows for text in (
        *row["_v21"]["thought"],*(s["text"] for s in row["_v21"]["submitted"])))
    return any(base.phrase_in(alias,joined) for alias in aliases)


def repeat_in_window(rows,i,role,*,revised=False,stop=None):
    intent=rows[i]["intent"]
    if not intent["queries"]:
        return None
    now=set(c for t in intent["targets"] for c in t["conditions"])
    names=answer_targets(intent,role)
    for earlier in reversed(rows[max(0,i-3):i]):
        old=earlier["intent"]
        old_conditions={c for t in old["targets"] for c in t["conditions"]}
        if not old["queries"] or not now <= old_conditions:
            continue
        if revised and rows[i]["step"]-earlier["step"]>3:
            continue
        choices=answer_targets(old,role)
        if (revised and not names and not choices and
                (not now or now!=old_conditions or not
                 evidence_words(" ".join(intent["queries"]),stop) & evidence_words(" ".join(old["queries"]),stop))):
            continue
        if len(choices)==len(names) and any(all(name_match(a,b) for a,b in zip(names,order))
                                           for order in permutations(choices)):
            return earlier["step"]
    return None
