"""Answer-anchored checks for LedgerCredit M2.2."""
from hashlib import sha256
import json
import re

import ledger_v201 as base
from rules_v212 import GENERIC_NAME, name_match, numeric_reference

STOP=set("a an the and or of to in by at on for from with as into per is was were are "
         "be been some this that there their it its which who what when where has have had".split())
CONFLICT_CUE=re.compile(
    r"\b(?:not|no|never|neither|nor|isn['’]t|aren['’]t|wasn['’]t|weren['’]t|doesn['’]t|didn['’]t|"
    r"contradict\w*|conflict\w*|mismatch\w*|inconsistent|wrong|fail\w*|instead of|"
    r"too early|too late|outside|exceed\w*|before|after|differ\w*|unlike|rule[sd]? out)\b"
    r"|不符|冲突|矛盾|不是|不对|不在|超过|早于|晚于",re.I)
VERDICTS=("一致","不一致","说不清")


def aliases(reference):
    values=reference if isinstance(reference,list) else [reference]
    return [a for a in values if isinstance(a,str) and a.strip()]


def name_tokens(value):
    return {w for w in base.words(value) if len(w)>=3 and w not in GENERIC_NAME|STOP}


def matches_gold(entity,reference):
    if not base.usable(entity):
        return False
    for alias in aliases(reference):
        if numeric_reference(alias):
            if base.norm(entity)==base.norm(alias) or base.phrase_in(alias,entity):
                return True
        elif (base.same(entity,alias) or name_match(entity,alias) or
              len(set(base.words(entity))-GENERIC_NAME-STOP)>=2 and base.phrase_in(entity,alias)):
            return True
    return False


def document_mentions(entity,case,up_to_step):
    if not base.usable(entity):
        return False
    bare=re.sub(r"\([^()]*\)|（[^（）]*）"," ",entity).strip()
    return any(isinstance(d.get("text"),str) and any(
        base.usable(name) and base.phrase_in(name,d["text"]) for name in (entity,bare))
        for step in case["steps"] if step["step"]<=up_to_step for d in step["docs"])


def token_overlap(quote,source,threshold,stop=frozenset()):
    tokens=set(base.words(quote))-stop
    return bool(tokens and len(tokens & set(base.words(source)))/len(tokens)>=threshold)


def has_valid_question_quote(quote,case):
    if not isinstance(quote,str) or not quote.strip():
        return False
    sources=[case["question"],*(c["text"] for c in case["conditions"])]
    return any(base.phrase_in(quote,s) for s in sources) or token_overlap(quote," ".join(sources),.5,STOP)


def premise_in_question(assumption,case):
    if not has_valid_question_quote(assumption.get("question_quote"),case):
        return False
    q_words=set(base.words(" ".join([case["question"],*(c["text"] for c in case["conditions"])])))
    tokens=[w for w in base.words(" ".join(assumption.get("terms") or [])) if len(w)>=2 and w not in STOP]
    return not tokens or sum(w in q_words for w in tokens)/len(tokens)>=.8


def restates_question(fact,case):
    source=" ".join([case["question"],*(c["text"] for c in case["conditions"])])
    tokens={w for w in base.words(fact["quote"]) if w not in STOP and len(w)>=2}-set(base.words(fact["object"]))
    return bool(tokens and len(tokens & set(base.words(source)))/len(tokens)>=.8)


def valid_conflict(quote,segments,*,full_text=None):
    if not isinstance(quote,str) or not base.norm(quote) or not CONFLICT_CUE.search(quote):
        return False
    phrase=base.norm(quote)
    if base.MISSING_EXT.search(phrase) and not base.NEGATIVE.search(phrase):
        return False
    if full_text and (phrase in base.norm(full_text) or base.phrase_in(quote,full_text)):
        return True
    windows=[*segments,*(f"{a} {b}" for a,b in zip(segments,segments[1:]))]
    return any(phrase in base.norm(s) or base.phrase_in(quote,s) or token_overlap(quote,s,.75) for s in windows)


def valid_p(raw):
    return (isinstance(raw,dict) and raw.get("verdict") in VERDICTS and
            isinstance(raw.get("reason"),str) and bool(raw["reason"].strip()))


def premise_key(body):
    premise=body["premise"]
    question=sha256(body["question"].encode("utf8")).hexdigest()
    key=[question,body["reference_answer"],base.norm(premise["text"]),
         sorted(base.norm(t) for t in premise["terms"])]
    return sha256(json.dumps(key,ensure_ascii=False,separators=(",",":")).encode("utf8")).hexdigest()


def mentions_name(name,text):
    parts=name_tokens(name)
    return base.phrase_in(name,text) or bool(parts and len(parts & set(base.words(text)))*2>=len(parts))


def missed_clues(scope,row,neighbors,labels,unoffered,reference,cited):
    pool={f["id"]:f for f in ([f for f in row["evidence"] if not f["old"]]+list(unoffered))}
    ref_names=[a for a in aliases(reference) if len(a.strip())>=4 and any(ch.isalpha() for ch in a)] \
              if not numeric_reference(reference) else []
    used=set().union(*(cited(r,decisions_only=False) for r in neighbors))
    text=" ".join(t for r in neighbors for t in (
        *r["_v21"]["thought"],*(s["text"] for s in r["_v21"]["submitted"])))
    bets=[r["bet"] for r in neighbors]
    search_targets=[t["object"] for r in neighbors[1:] for t in r["intent"]["targets"]]
    if any(mentions_name(name,text) for name in ref_names):
        return []
    missed=[]
    for i,f in pool.items():
        label=labels[scope,row["step"],i]
        if label!="命中答案" and (label=="无关干扰" or not any(
                base.phrase_in(name,f["quote"]) for name in ref_names)):
            continue
        if (i in used or any(name_match(f["object"],x) for x in bets+search_targets) or
                mentions_name(f["object"],text)):
            continue
        missed.append(f)
    return missed
