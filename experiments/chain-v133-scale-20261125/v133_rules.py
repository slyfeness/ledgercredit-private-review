"""The v13.3 changes around the frozen ledger."""
import ledger_v133 as ledger
from v12_rules import fact_rows, restriction_errors

Q1_CONFIGS = (
    {"temperature": 0, "seed": 2026112004},
    {"temperature": 0.7, "seed": 2026112005},
    {"temperature": 0.7, "seed": 2026112006},
)


def combine_votes(calls, question, known):
    ballots = []
    for index, call in enumerate(calls, 1):
        restrictions = (call["parsed"] or {}).get("restrictions", [])
        invalid = restriction_errors(restrictions, question, known)
        rejected = {item["index"] for item in invalid}
        kept = [item["words"].strip() for j, item in enumerate(restrictions) if j not in rejected]
        ballots.append({"number": index, "yes": bool(kept), "restrictions": kept,
                        "rejected": invalid, "call": call})
    yes = sum(ballot["yes"] for ballot in ballots)
    majority = yes >= 2
    restriction = "；".join(next(b["restrictions"] for b in ballots if b["yes"])) if majority else ""
    first = calls[0]["parsed"] or {}
    targets = [{"object": row["object"], "conditions": row["conditions"], "restriction": restriction}
               for row in first.get("targets", [])]
    return targets, {"ballots": ballots, "yes_count": yes, "has_restriction": majority,
                     "restriction": restriction, "changed_from_primary": majority != ballots[0]["yes"]}


def check_document_facts(value):
    if not isinstance(value, dict) or not isinstance(value.get("facts"), list):
        return ["facts 必须是数组"]
    errors = []
    if len(value["facts"]) > 3:
        errors.append("同一篇文档最多 3 条 facts")
    for index, fact in enumerate(value["facts"], 1):
        if not isinstance(fact, dict) or not isinstance(fact.get("key"), str):
            errors.append(f"第 {index} 条事实必须带字符串字段 key，只对上时间或数量范围时填空字符串")
    return errors


def filter_facts(value, ids, shown, names):
    validated, rejected = fact_rows(value, ids, shown)
    invalid = {row["index"] for row in rejected}
    source_rows = (source for j, source in enumerate(value["facts"]) if j not in invalid)
    accepted, dropped = [], []
    for source, fact in zip(source_rows, validated, strict=True):
        key = source["key"]
        if key.strip() or any(ledger.same(fact["about"], name) for name in names):
            accepted.append({**fact, "key": key})
        else:
            dropped.append(source)
    return accepted, rejected, dropped


def ledger_record(record):
    return {**record, "steps": [
        {**step, "evidence": [{**ev, "key": ev["evidence_id"]} for ev in step["evidence"]]}
        for step in record["steps"]
    ]}
