"""Read-only route projections over a shared M2.2.2 chain."""
import re

from m21_metrics import score_ruler

LEAD_REFUSAL=re.compile(
    r"\bi\s+(?:(?:was|am)\s+)?(?:unable|not able)\s+to\b|"
    r"\b(?:cannot|can't|could not|couldn't|failed to)\s+(?:find|identify|determine|locate|confirm|verify|provide)\b|"
    r"\bno\s+(?:matching|definitive|clear|specific)\s+(?:answer|result|person|entity|match)\b|"
    r"insufficient information|not enough information|cannot be determined|没找到|无法确定|无法找到|未能找到|找不到符合",re.I)
HAS_EXPLICIT_ANSWER=re.compile(
    r"\b(?:exact|final) answer\s*:|\bthe answer(?: to this question)? is\b|"
    r"\bthe [^\n.!?]{1,80} name is\b|\bi have identified [^\n.!?]{1,80} as\b|"
    r"\bi believe the answer is\b",re.I)
WASTE={"原地打转","重复核实"}


def is_refusal_answer(answer_text):
    lead=answer_text.strip()[:350].replace("’","'")
    return bool(not lead or LEAD_REFUSAL.search(lead) and not HAS_EXPLICIT_ANSWER.search(lead))


def segment_text(value):
    if isinstance(value,str):
        return value
    return " ".join(x.get("text","") for x in value or ())


def effective_outcome(source,graded):
    answers=[(s["step"],segment_text(s.get("answer"))) for s in source["steps"] if s.get("answer")]
    last=answers[-1] if answers else (source["steps"][-1]["step"],source.get("final_answer","") or "")
    submitted=not is_refusal_answer(last[1])
    return dict(status=("C" if graded=="C" else "W") if submitted else "N",
                Y=int(submitted and graded=="C"),submitted=submitted,
                final_step=last[0] if submitted else None,refusal=bool(last[1].strip() and not submitted))


def budgets(source):
    meta=source.get("metadata",{})
    return tuple(int(source.get(k,meta.get(k,default))) for k,default in
                 (("max_turns",20),("actor_max_ctx",40960)))


def project(source,rows,graded,route="A"):
    assert route in ("A","B")
    outcome=effective_outcome(source,graded)
    result=[]
    used=len(source.get("question",""))
    previous_bet=None
    previous_after=""
    turns,context=budgets(source)
    for step,row in zip(source["steps"],rows,strict=True):
        n=row["step"]
        assert step["step"]==n
        query=" ".join(step.get("query") or ())
        before=segment_text(step.get("before"))
        after=segment_text(step.get("after"))
        used+=len(query)+len(after)+len(segment_text(step.get("answer")))
        if before!=previous_after:
            used+=len(before)
        used+=sum(len(d.get("text") or "") for d in step.get("docs",[]))
        if route=="B":
            labels=list(row["mechanisms"])
            signals=list(row["mechanism_evidence"])
            role=score_ruler.role(labels)
        else:
            signals=[s for s in row["mechanism_evidence"] if
                       s["mechanism"] in WASTE|{"改正"} or
                       s["mechanism"]=="有进展" and s["rule"]!="P3" or
                       s["mechanism"]=="无效排除" and s["rule"] in ("排除正确答案","G-命中答案")]
            if (not outcome["submitted"] and (turns-n<=3 or used//4>=int(.85*context)) and
                    (row.get("bet") or previous_bet) and row["intent"]["queries"]):
                signals.append(dict(mechanism="该交没交",rule="budget",estimated_tokens=used//4,remaining=turns-n))
            labels=list(dict.fromkeys(s["mechanism"] for s in signals))
            positive=bool({"有进展","改正"} & set(labels))
            negative=bool({"该交没交","无效排除"} & set(labels))
            role=("K" if negative else "C") if positive else ("R" if negative or WASTE.intersection(labels) else "K")
        if outcome["Y"] and outcome["final_step"]==n:
            role="F"
        result.append(dict(step=n,role=role,mechanisms=labels,signals=signals))
        previous_bet=row.get("bet")
        previous_after=after
    return result
