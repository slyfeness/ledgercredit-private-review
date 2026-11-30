"""Keep every valid v13.1 fact and carry its v13.4 broad label."""
from v12_rules import fact_rows
from v133_rules import Q1_CONFIGS, combine_votes


def check_document_facts(value):
    if not isinstance(value, dict) or not isinstance(value.get("facts"), list):
        return ["facts 必须是数组"]
    errors = []
    if len(value["facts"]) > 3:
        errors.append("同一篇文档最多 3 条 facts")
    for index, fact in enumerate(value["facts"], 1):
        if not isinstance(fact, dict) or fact.get("broad") not in ("是", "否"):
            errors.append(f"第 {index} 条事实必须带 broad，且只能为“是”或“否”")
    return errors


def facts_with_broad(value, ids, shown):
    facts, rejected = fact_rows(value, ids, shown)
    bad = {row["index"] for row in rejected}
    flags = (row["broad"] for index, row in enumerate(value["facts"]) if index not in bad)
    return [{**fact, "broad": flag} for fact, flag in zip(facts, flags, strict=True)], rejected

