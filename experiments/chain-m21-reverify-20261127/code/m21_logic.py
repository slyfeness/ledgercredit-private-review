"""Deterministic date, document-provenance, and stall helpers for M2.1."""
from calendar import month_abbr, month_name
import re

from ledger_v201 import document_sentences, usable


DATE_ASK=re.compile(r"\b(?:date|day|year|month|when|century|decade)\b",re.I)
MONTHS="(?:"+"|".join(re.escape(w) for w in [*month_name,*month_abbr] if w)+")"
DAY=r"(?:0?[1-9]|[12][0-9]|3[01])(?:st|nd|rd|th)?"
SPECIFIC_DATE=re.compile(rf"\b(?:{MONTHS}\.?\s+{DAY}|{DAY}\s+{MONTHS}\.?|[0-9]{{4}}[-/]\d{{1,2}}[-/]\d{{1,2}})\b",re.I)
PREMISE_WORD=re.compile(r"[a-z0-9À-ɏ]+")


def scan_premise_tokens(case,step):
    """Use the original return, keeping the first raw source of each word for audit."""
    seen={}
    for prev in case["steps"]:
        if prev["step"]>=step:
            continue
        for doc in prev["docs"]:
            text=doc.get("text")
            if isinstance(text,str):
                for word in PREMISE_WORD.findall(text.casefold()):
                    seen.setdefault(word,(prev["step"],str(doc["doc"]),text))
    return seen


def context_for_words(words,locations):
    by_doc={}
    for word in sorted(words):
        step,doc,text=locations[word]
        bag=by_doc.setdefault((step,doc,text),set())
        bag.add(word)
    result=[]
    for (step,doc,text),wanted in by_doc.items():
        sentences=document_sentences(text)
        for sent in sentences:
            overlap=wanted & set(PREMISE_WORD.findall(sent["text"].casefold()))
            if overlap:
                result.append(dict(step=step,doc=doc,quote=sent["text"],terms=sorted(overlap)))
                wanted-=overlap
                if not wanted:
                    break
    return result


def stall_event(rows,index,match,matched_pair,supported):
    row=rows[index]
    if (any(supported(f) for f in row["facts"]) or any(
            e["type"] in {"确认","回头采纳"} or e["type"]=="新候选" and e.get("grounded")
            for e in row["state_changes"])):
        return None
    t=row["intent"]
    confirmed=row["ledger_after"]["confirmed"]
    unconfirmed=[(tg["object"],cid) for tg in t["targets"] if usable(tg["object"])
                 for cid in tg["conditions"] if not matched_pair(confirmed,tg["object"],cid,match)]
    if unconfirmed:
        hits=[r["step"] for r in rows[max(0,index-3):index] if any(
            match(obj,tg["object"]) and cid in tg["conditions"] for tg in r["intent"]["targets"]
            for obj,cid in unconfirmed)]
        return dict(earlier_step=hits[-1],stall_branch="named") if len(hits)>=2 else None
    if t["queries"] and not row["facts"]:
        def unknown(intent):
            return {(tg["role"],cid) for tg in intent["targets"] if not usable(tg["object"])
                    for cid in tg["conditions"]}
        current=unknown(t)
        hit=next((r["step"] for r in reversed(rows[max(0,index-2):index])
                  if current & unknown(r["intent"])),None)
        if hit is not None:
            return dict(earlier_step=hit,stall_branch="empty_unknown")
    return None
