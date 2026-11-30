"""Independent annotation records and deterministic temporal derivations."""
from collections import defaultdict
import re
import unicodedata


def require(ok, message):
    if not ok:
        raise ValueError(message)


def result_snippets(items):
    out = []
    for row in items[:5]:
        title, snippet = row.get("title") or "", row.get("snippet") or ""
        if not title:
            match = re.match(r"^Title:[ \t]*(.+?)(?:\r?\n|$)", snippet, re.IGNORECASE)
            if match:
                title = match[1]
        out.append({"title":title[:240], "snippet":snippet[:1200]})
    return out


def distinct_ids(value, allowed):
    return (isinstance(value, list) and all(isinstance(v, str) and v in allowed for v in value)
            and len(set(value)) == len(value))


def check_conditions(row, question):
    require(isinstance(row, dict) and set(row) == {"conditions"}, "condition_object")
    conditions = row["conditions"]
    require(isinstance(conditions, list) and bool(conditions), "condition_list")
    for index, item in enumerate(conditions, 1):
        require(isinstance(item, dict) and set(item) == {"id", "text", "type", "objects"}, "condition_fields")
        require(item["id"] == f"c{index}", "condition_id")
        require(item["type"] in ("identity", "field", "peripheral"), "condition_type")
        require(isinstance(item["text"], str) and item["text"].strip() and item["text"] in question, "condition_span")
        require(isinstance(item["objects"], list)
                and all(isinstance(x, str) and x.strip() for x in item["objects"]), "condition_objects")
    return row


def check_call(row, index, allowed, snippets):
    fields = {"call_idx", "target", "target_entity", "strategy_change", "outcome",
              "evidence_quote", "next_step_changed"}
    require(isinstance(row, dict) and set(row) == fields, "call_fields")
    require(type(row["call_idx"]) is int and row["call_idx"] == index, "call_idx")
    target, entity = row["target"], row["target_entity"]
    require(target == ["none"] or (distinct_ids(target, allowed) and bool(target)), "call_target")
    require(entity is None or (isinstance(entity, str) and bool(entity.strip())), "call_entity")
    require(all(type(row[k]) is bool for k in ("strategy_change", "next_step_changed")), "call_boolean")
    outcome, quote = row["outcome"], row["evidence_quote"]
    require(outcome in ("supported", "refuted", "partial", "no_info") and isinstance(quote, str), "call_outcome")
    require((outcome == "no_info" and quote == "") or
            (outcome != "no_info" and 0 < len(quote.split()) <= 40 and
             any(quote in s["title"] or quote in s["snippet"] for s in snippets)), "call_quote")
    return row


def check_round(row, allowed, scoped):
    fields = {"current_candidate", "closed_conditions", "used_feedback"}
    require(isinstance(row, dict) and set(row) == fields, "round_fields")
    candidate = row["current_candidate"]
    require(candidate is None or (isinstance(candidate, str) and bool(candidate.strip())), "round_candidate")
    require(distinct_ids(row["closed_conditions"], allowed), "round_closed")
    used = row["used_feedback"]
    require(isinstance(used, list), "round_usage")
    taken = set()
    for item in used:
        require(isinstance(item, dict) and set(item) == {"call_idx", "condition_ids"}, "round_use_fields")
        index, ids = item["call_idx"], item["condition_ids"]
        require(type(index) is int and index in scoped and index not in taken, "round_use_source")
        require(distinct_ids(ids, scoped[index]) and ids, "round_use_conditions")
        taken.add(index)
    return row


def answer_key(value):
    if value is None:
        return None
    normalized = unicodedata.normalize("NFKC", value).casefold()
    normalized = " ".join(normalized.split()).strip(" .!?。！？'\"“”‘’")
    return normalized or None


def derived(conditions, calls, rounds, submitted_answer):
    required = {row["id"] for row in conditions if row["type"] in ("identity", "field")}
    by_round = {row["round_id"]:row for row in rounds}
    by_call_round = defaultdict(list)
    for call in calls:
        by_call_round[call["round_id"]].append(call)
    answer = answer_key(submitted_answer)
    lock_round = None
    if answer:
        for row in reversed(rounds):
            if row["status"] != "ok" or answer_key(row["current_candidate"]) != answer:
                break
            lock_round = row["round_id"]

    closure_round, supported, closed = None, set(), set()
    for row in rounds:
        current = row["round_id"]
        if row["status"] == "ok":
            closed.update(row["closed_conditions"])
            if lock_round is not None and current >= lock_round and required <= supported | closed:
                closure_round = current
                break
        for call in by_call_round[current]:
            if call["status"] == "ok" and call["fed_to_model"] and call["outcome"] == "supported":
                supported.update(call["target"])

    adopted, not_adopted, unresolved = [], [], []
    round_positions = {row["round_id"]:i for i,row in enumerate(rounds)}
    for call in calls:
        if call["status"] != "ok" or call["outcome"] != "supported":
            continue
        idx = call["call_idx"]
        pos = round_positions[call["round_id"]]
        following = rounds[pos + 1:pos + 3] if call["fed_to_model"] else []
        for condition in call["target"]:
            if condition == "none":
                continue
            was_closed = condition in rounds[pos]["closed_conditions"]
            adopted_in = (following[0]["round_id"]
                          if following and len(call["target"]) == 1 and call["next_step_changed"] else None)
            for row in following:
                if adopted_in is not None:
                    break
                if row["status"] != "ok":
                    continue
                newly_closed = condition in row["closed_conditions"] and not was_closed
                used = any(use["call_idx"] == idx and condition in use["condition_ids"] for use in row["used_feedback"])
                if newly_closed or used:
                    adopted_in = row["round_id"]
                    break
                was_closed = condition in row["closed_conditions"]
            state = {"call_idx":idx, "condition":condition}
            if adopted_in is not None:
                adopted.append({**state, "round_id":adopted_in})
            elif any(row["status"] != "ok" for row in following):
                unresolved.append(state)
            else:
                not_adopted.append({**state, "observed_following_rounds":len(following)})

    loops, resumed, seen = [], [], set()
    prior_key = None
    group_key, group, candidate = None, [], None

    def finish():
        if len(group) > 1:
            loops.append({"target":group[0]["target"], "target_entity":group[0]["target_entity"],
                          "calls":[row["call_idx"] for row in group]})

    for call in calls:
        valid = call["status"] == "ok"
        entity = answer_key(call.get("target_entity"))
        key = ((tuple(sorted(call["target"])), entity)
               if valid and "none" not in call["target"] and entity else None)
        if key is not None:
            if key in seen and key != prior_key:
                resumed.append(call["call_idx"])
            seen.add(key)
        prior_key = key
        rd = by_round[call["round_id"]]
        reported_candidate = answer_key(rd["current_candidate"]) if rd["status"] == "ok" else None
        changed_candidate = bool(candidate and reported_candidate and candidate != reported_candidate)
        if reported_candidate:
            candidate = reported_candidate
        quiet = (key is not None and call["outcome"] not in ("supported","refuted")
                 and not call["strategy_change"] and not call["next_step_changed"])
        if not quiet or key != group_key or changed_candidate:
            finish()
            group = []
        group_key = key if quiet else None
        if quiet:
            group.append(call)
    finish()
    return {"lock_round_id":lock_round, "closure_round_id":closure_round, "loop_groups":loops,
            "repeated_call_indices":[idx for group in loops for idx in group["calls"][1:]],
            "resumed_call_indices":resumed, "adopted":adopted, "retrieved_not_adopted":not_adopted,
            "adoption_unresolved":unresolved}

