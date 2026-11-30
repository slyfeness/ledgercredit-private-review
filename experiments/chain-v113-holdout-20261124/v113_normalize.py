"""v11.2 response normalization and scoped retry for the frozen Judge prompts."""
from collections import Counter
import re
import unicodedata

import ledger_v113 as ledger


def normalize_action(action, question, conditions, known):
    def comparable(value):
        return "".join(c for c in unicodedata.normalize("NFKC", value).casefold() if c.isalnum())

    result = {**action, "targets": []}
    rejected = []
    question_text = comparable(question)
    for index, target in enumerate(action.get("targets", [])):
        kept = []
        entries = target.get("restrictions", [])
        if not isinstance(entries, list):
            rejected.append({"target_index": index, "value": entries, "reason": "invalid_restrictions_array"})
            entries = []
        for entry in entries:
            reason = None
            if not isinstance(entry, dict):
                reason = "invalid_entry"
            else:
                condition, quote, narrowed = (entry.get(k) for k in ("condition", "question_says", "narrowed_to"))
                if not isinstance(condition, str) or condition not in conditions:
                    reason = "unknown_condition"
                elif not isinstance(quote, str) or not comparable(quote) or comparable(quote) not in question_text:
                    reason = "question_quote_not_found"
                elif not isinstance(narrowed, str) or not narrowed.strip():
                    reason = "empty_narrowed_to"
                elif any(ledger.same(narrowed, name) for name in known):
                    reason = "matches_known_object"
            if reason:
                rejected.append({"target_index": index, "value": entry, "reason": reason})
            else:
                kept.append(entry)
        sanitized = {k: v for k, v in target.items() if k != "guesses"}
        result["targets"].append({**sanitized, "restrictions": kept,
                                  "restriction": "；".join(r["narrowed_to"].strip() for r in kept)})
    return result, rejected


def normalize_b2(value, conditions, sentences, fresh, earlier):
    changes = []
    output = {}
    value = value if isinstance(value, dict) else {}
    condition_tokens = {c.casefold(): c for c in conditions}

    def ids(value, allowed=None):
        # A bare ID is recoverable. An arbitrary string or invalid ID is discarded.
        values = [value] if isinstance(value, str) else value if isinstance(value, list) else []
        return list(dict.fromkeys(i for i in values if isinstance(i, str) and i.strip()
                                  and (allowed is None or i in allowed)))

    def text(value):
        return value if isinstance(value, str) else ""

    def audit(path, before, after, *, count=True):
        if before != after:
            changes.append({"path": path, "before": before, "after": after, "field_normalized": count})
        return after

    def mapped(row, path, transforms):
        return {key: audit(f"{path}.{key}", row.get(key), func(row.get(key)))
                for key, func in transforms.items()}

    def rows(name, make):
        raw = value.get(name, [])
        if not isinstance(raw, list):
            audit(name, raw, [])
            return []
        result = []
        for index, row in enumerate(raw):
            path = f"{name}[{index}]"
            transformed = make(row, path) if isinstance(row, dict) else None
            if transformed is None:
                audit(path, row, None, count=False)
            else:
                result.append(transformed)
        return result

    def verdict(row, path):
        key = row.get("id")
        v = text(row.get("verdict")).strip()
        if not isinstance(key, str) or key not in fresh or v not in ("采纳", "不信", "没理会"):
            return None
        return {"id": key, **mapped(row, path, {"verdict": lambda _: v,
                "reason": text, "ids": lambda x: ids(x, sentences)})}

    def prior(row, path):
        key = row.get("id")
        if not isinstance(key, str) or key not in earlier:
            return None
        return {"id": key, **mapped(row, path, {"ids": lambda x: ids(x, sentences)})}

    def exclusion(row, path):
        if not text(row.get("object")).strip():
            return None
        basis = text(row.get("basis")).strip()
        embedded = [condition_tokens[x.casefold()] for x in re.findall(r"(?<![A-Za-z0-9_])(?:[Cc][0-9]+|[Aa])(?![A-Za-z0-9_])", basis)
                    if x.casefold() in condition_tokens]
        is_condition = basis.startswith("条件") or bool(re.search(r"(?<![A-Za-z0-9_])(?:[Cc][0-9]+|[Aa])(?![A-Za-z0-9_])", basis))
        normalized = "条件" if is_condition else "题外" if "题外" in basis else "无依据" if "无依据" in basis else None
        if normalized is None:
            return None
        valid = text(row.get("valid")).strip()
        validity = ("不成立" if "不成立" in valid else
                    "看不出" if "看不出" in valid or "无法判断" in valid or "不确定" in valid else
                    "成立" if "成立" in valid else "看不出")
        return {"object": row["object"], **mapped(row, path, {
            "reason": text, "basis": lambda _: normalized, "valid": lambda _: validity,
            "basis_conditions": lambda x: list(dict.fromkeys(ids(x, conditions) + embedded)),
            "ids": lambda x: ids(x, sentences)})}

    def assertion(row, path):
        if not text(row.get("claim")).strip():
            return None
        return {"claim": row["claim"], **mapped(row, path, {
            "conditions": lambda x: ids(x, conditions), "tokens": ids, "ids": lambda x: ids(x, sentences)})}

    output["evidence"] = rows("evidence", verdict)
    by_id = {}
    for row in output["evidence"]:
        if row["id"] in by_id:
            audit(f"evidence.{row['id']}.duplicate", row, None, count=False)
        else:
            by_id[row["id"]] = row
    output["evidence"] = list(by_id.values())
    output["earlier_adopted"] = rows("earlier_adopted", prior)
    output["excluded"] = rows("excluded", exclusion)
    output["assertions"] = rows("assertions", assertion)
    chain = value.get("answer_chain")
    if not (isinstance(chain, dict) and "answer" in chain
            and (chain["answer"] is None or isinstance(chain["answer"], str) and chain["answer"].strip())
            and isinstance(chain.get("linked"), list)
            and all(isinstance(r, dict) and bool(text(r.get("object")).strip()) for r in chain["linked"])):
        output["answer_chain"] = audit("answer_chain", chain, None)
    else:
        output["answer_chain"] = {"answer": chain["answer"], "linked": [
            {"object": row["object"], **mapped(row, f"answer_chain.linked[{i}]",
                                             {"conditions": lambda x: ids(x, conditions)})}
            for i, row in enumerate(chain["linked"])]}
    return output, changes


def checked_b2(folder, prompt, body, cfg, conditions, sentences, fresh, earlier, send):
    attempts, errors = [], []
    best, verdicts = {}, {}
    last_parse = None
    for number in range(1, 4):
        payload = {**body, "上一次校验错误": errors} if errors else body
        parsed, error, receipts = send(folder, f"B2.try{number}", prompt, payload, cfg, max_retries=0)
        receipt, = receipts
        normalized, changes = (None, []) if error else normalize_b2(parsed, conditions, sentences, fresh, earlier)
        if normalized is not None:
            last_parse = normalized
            for key in ("earlier_adopted", "excluded", "assertions"):
                if isinstance(parsed, dict) and isinstance(parsed.get(key), list):
                    best[key] = normalized[key]
            verdicts.update({r["id"]: r for r in normalized["evidence"]})
        missing = sorted(fresh - verdicts.keys())
        errors = [error] if error else [f"这些本步证据缺少 verdict：{', '.join(missing)}"] if missing else []
        attempts.append({"attempt": number, "errors": errors, "receipt": receipt,
                         "normalization": changes, "normalized_reply": normalized})
        if not errors:
            if {r["id"] for r in normalized["evidence"]} == fresh:
                best = {k: normalized[k] for k in ("earlier_adopted", "excluded", "assertions")}
            break
    partial = {k: best.get(k, []) for k in ("earlier_adopted", "excluded", "assertions")}
    partial["evidence"] = [verdicts[key] for key in sorted(verdicts)]
    partial["answer_chain"] = None if last_parse is None else last_parse["answer_chain"]
    return {"passed": not errors, "parsed": partial, "attempts": attempts, "unjudged_evidence": missing,
            "normalized_fields": sum(change["field_normalized"] for a in attempts for change in a["normalization"])}
