"""Deterministic role and document handling for the revised v21.4 experiment."""
from collections import defaultdict
from calendar import month_abbr, month_name
import re

from ledger_v201 import clean_document, new_document, phrase_in, unique
from rules_v212 import numeric_reference

MONTH = "(?:"+"|".join(re.escape(m) for m in [*month_name,*month_abbr] if m)+")"
DAY = r"[0-9]{1,2}(?:st|nd|rd|th)?"
NAMED_DATE = re.compile(rf"(?:{MONTH}\.?\s+(?:{DAY},?\s+)?[0-9]{{4}}|{DAY}\s+{MONTH}\.?\s+[0-9]{{4}})",
                        re.IGNORECASE)


def scan_excluded(value):
    return numeric_reference(value) or bool(isinstance(value,str) and NAMED_DATE.fullmatch(value.strip()))


def merge_linked_roles(case):
    related=[c["role"] for c in case["conditions"] if c["role"] and c["role"]!=case["answer_role"]]
    return case|{"linked_roles":unique([*case["linked_roles"],*related])}


def span_in_order(span,quote):
    if not isinstance(span,str):
        return False
    fragments=[" ".join(s.casefold().split()) for s in re.split(r"\.{2,}|…",span)]
    fragments=[s for s in fragments if s]
    if not fragments:
        return False
    text=" ".join(quote.casefold().split())
    start=0
    for part in fragments:
        index=text.find(part,start)
        if index<0:
            return False
        start=index+len(part)
    return True


def expanded_g_pool(case,reference,rows):
    """Return additional G facts by source step after the chain has already been constructed."""
    aliases=reference if isinstance(reference,list) else [reference]
    aliases=[] if numeric_reference(reference) else unique(
        a.strip() for a in aliases if isinstance(a,str) and len(a.strip())>=4 and
        any(ch.isalpha() for ch in a) and not scan_excluded(a))
    output={}
    for source,row in zip(case["steps"],rows,strict=True):
        n=source["step"]
        assert n==row["step"]
        exposed={f["id"] for f in row["evidence"] if not f["old"]}
        extra=[]
        by_document=defaultdict(list)
        for fact in row["facts"]:
            by_document[fact["document_index"]].append(fact)
            if fact["id"] not in exposed and any(c["effect"]=="支持" for c in fact["conditions"]):
                extra.append(fact|dict(source="未送 Q 的 D 支持",old=False))
        if aliases:
            for pos,doc in enumerate(source["docs"],1):
                if not new_document(doc) or any(phrase_in(alias,f["object"]) or phrase_in(alias,f["quote"])
                                               for f in by_document[pos] for alias in aliases):
                    continue
                _,sentences,_,_=clean_document(doc["text"],str(doc["doc"]))
                found=[]
                for s in sentences:
                    alias=next((a for a in aliases if phrase_in(a,s["text"])),None)
                    if alias is not None:
                        found.append((alias,s))
                        if len(found)==2:
                            break
                if found:
                    extra.append(dict(id=f"{n}.{pos}.scan",doc=str(doc["doc"]),object=found[0][0],
                        role=case["answer_role"],quote="\n".join(s["text"].strip() for _,s in found),
                        sent_ids=[s["id"] for _,s in found],conditions=[],source_step=n,document_index=pos,
                        source="答案句直扫",old=False))
        output[n]=extra
    return output
