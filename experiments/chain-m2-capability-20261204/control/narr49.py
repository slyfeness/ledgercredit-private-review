"""Build a time-aligned M2 ledger from independent evidence and cognition records."""
from collections import defaultdict
import json
import re

import narr44 as baseline
import narr48 as evidence_baseline
import stage_chain as stage_baseline


def records(value):
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def string(value):
    return value.strip() if isinstance(value, str) else ""


def literal_spans(quote, text):
    quote = string(quote)
    if not quote:
        return []
    pattern = r"\s+".join(re.escape(piece) for piece in quote.split())
    return [{"start": m.start(), "end": m.end(), "text": text[m.start():m.end()]}
            for m in re.finditer(pattern, text)]


def citations(quotes, text, reference):
    checked = []
    for quote in quotes if isinstance(quotes, list) else []:
        spans = literal_spans(quote, text)
        checked.append({"reference": reference, "quote": quote, "matches": len(spans),
                        **(spans[0] if spans else {"start": None, "end": None})})
    return checked


def legacy_units(trace, stop):
    """Adapt archival display rows. Original native positions are intentionally absent."""
    stages = trace["stages"]
    units = []
    for index, stage in enumerate(stages):
        call = index + 1
        if stage["n"] != call:
            raise ValueError("Non-contiguous archival tool rows")
        before = stage["pre"]
        previous = stages[index - 1]["after"] if index else ""
        if before and previous and before != previous:
            raise ValueError(f"S{call}: distinct pre and previous post views require native mapping")
        unit_id = f"S{call}"
        queries = [{"id": f"{unit_id}/Q{i}", "query": query}
                   for i, query in enumerate(stage["queries"], 1)]
        if not queries:
            raise ValueError(f"{unit_id}: archived tool row has no action")
        units.append({"id": unit_id, "kind": "tool", "text": before or previous,
                      "queries": queries, "answer": "", "visible_through": index,
                      "archived_views": ([f"S{call}.pre"] if before else [])
                      + ([f"S{index}.after"] if previous else []),
                      "subcall_return_mapping_verified": False})
    last = stages[-1]["after"] if stages else trace.get("generation", "")
    answer = trace["final"]["text"] if trace["final"]["submitted"] else ""
    if trace["final"]["submitted"] or last:
        unit_id, kind = ("F", "final") if trace["final"]["submitted"] else (f"S{len(stages)+1}", "partial")
        units.append({"id": unit_id, "kind": kind, "text": last, "queries": [],
                      "answer": answer, "visible_through": len(stages), "termination": stop,
                      "archived_views": ([f"S{len(stages)}.after"] if stages else ["generation"])
                      if last else [],
                      "subcall_return_mapping_verified": False})
    return units


def cognition_messages(prompt, question, needs, unit, template=None):
    data = dict(question=question, needs_text=baseline.needs_text(needs),
                generation_text=unit["text"], actual_queries=json.dumps(unit["queries"], ensure_ascii=False),
                final_answer=unit["answer"])
    user = template.format(**data) if template else json.dumps(data, ensure_ascii=False)
    return [{"role": "system", "content": prompt}, {"role": "user", "content": user}]


def observation_rows(trace):
    rows, first_by_content, known_docs, seen_ids = {}, {}, set(), {}
    for stage in trace["stages"]:
        call = stage["n"]
        firings = []
        for index, doc in enumerate(stage["docs"], 1):
            doc_id = str(doc["id"])
            key = stage_baseline.doc_key(doc_id)
            text = doc["text"] if doc.get("new") else ""
            status = "old_doc_new_fragment" if key in known_docs else "new_doc"
            repeat_of = None
            if not doc.get("new"):
                status = "repeat_omitted"
                repeat_of = seen_ids.get((doc.get("first_step"), doc_id))
            elif not text:
                status = "return_text_missing"
            elif (key, text) in first_by_content:
                status = "repeat_identical_fragment"
                repeat_of = first_by_content[(key, text)]
            uid = f"S{call}/D{index}"
            if text:
                first_by_content.setdefault((key, text), uid)
                seen_ids.setdefault((call, doc_id), uid)
            known_docs.add(key)
            firings.append({"id": uid, "doc": doc_id, "title": doc["title"], "call": call,
                            "text": text, "status": status, "repeat_of": repeat_of})
        rows[call] = {"firings": firings}
    return rows


def valid_needs(value, valid):
    accepted, invalid, normalized = [], [], []
    for original in value if isinstance(value, list) else []:
        key = str(original).strip()
        matched = key if key in valid else f"C{key}" if key.isdecimal() else ""
        if matched not in valid:
            invalid.append(original)
            continue
        if key != matched:
            normalized.append({"input": original, "id": matched})
        if matched not in accepted:
            accepted.append(matched)
    return {"needs": accepted, "invalid_needs": invalid, "normalized_needs": normalized}


def evidence_records(call, row, candidates, valid):
    result = []
    available = [source for source in candidates if source["text"]]
    for ordinal, item in enumerate(records(row), 1):
        reported = string(item.get("doc"))
        declared = [f for f in available if f["doc"] == reported]
        quoted = item.get("quotes")
        matching = [(f, citations(quoted, f["text"], f["id"])) for f in available]
        complete = [(f, c) for f, c in matching if c and all(s["matches"] for s in c)]
        matches = [pair for pair in complete if pair[0] in declared] or complete
        fragment, checked = matches[0] if len(matches) == 1 else ({}, [])
        result.append({"id": f"S{call}/E{ordinal}", "arrival": f"S{call}", "call": call,
                       "doc": fragment.get("doc"), "doc_as_reported": reported,
                       "fragment": fragment.get("id"), "citations": checked,
                       "citation_status": "repaired_doc_id" if fragment and fragment["doc"] != reported
                       else "located" if fragment else "ambiguous" if matches else "unresolved",
                       "valid": bool(fragment), "raw_quotes": quoted, "object": string(item.get("object")),
                       "note": string(item.get("note")), **valid_needs(item.get("needs"), valid)})
    return result


def lookup(judgment, visible_through, observations, evidence):
    """Lexical candidates only. Both term weights and candidates use the visible prefix."""
    fragments = [f for call, row in observations.items() if call <= visible_through
                 for f in row["firings"] if f["text"]]
    hint = judgment["source_hint"]
    terms = evidence_baseline.raw_terms(" ".join([judgment["object"], judgment["text"]]))
    corpus = {f["id"]: stage_baseline.fold(f["text"]) for f in fragments}
    doc_keys = {stage_baseline.doc_key(f["doc"]) for f in fragments}
    weighted = []
    for term, weight in terms:
        pattern = re.compile(r"(?<!\w)" + re.escape(stage_baseline.fold(term)) + r"(?!\w)")
        frequency = len({stage_baseline.doc_key(f["doc"]) for f in fragments
                         if pattern.search(corpus[f["id"]])})
        weighted.append((term, 1 if " " not in term and frequency * 2 > len(doc_keys) else weight))
    hits, located = [], []
    for f in fragments:
        hint_key = stage_baseline.fold(hint)
        if hint and (hint == f["doc"] or (hint_key and hint_key == stage_baseline.fold(f["title"]))):
            located.append(f["id"])
        offsets = [(term, weight, span["start"], span["end"]) for term, weight in weighted
                   for span in literal_spans(term, f["text"])]
        if not offsets:
            continue
        anchor = max(offsets, key=lambda item: (item[1], len(item[0]), -item[2]))
        start, end = max(0, anchor[2] - 120), min(len(f["text"]), anchor[3] + 120)
        nearby = [match for match in offsets if start <= match[2] and match[3] <= end]
        score = sum({term: weight for term, weight, _, _ in nearby}.values())
        if score < 1:
            continue
        ids = [e["id"] for e in evidence if e["valid"] and e["fragment"] == f["id"]
               and any(s["start"] <= a and b <= s["end"] for s in e["citations"] for _, _, a, b in nearby)]
        hits.append({"fragment": f["id"], "arrival_call": f["call"], "start": start, "end": end,
                     "snippet": f["text"][start:end], "score": score,
                     "matched": sorted({t for t, _, _, _ in nearby}), "evidence_ids": ids})
    hits.sort(key=lambda h: (-h["score"], h["arrival_call"], h["fragment"], h["start"]))
    return {"verified": False, "document_candidates": located, "hits": hits[:5],
            "status": "fragment_candidates" if hits else "document_candidates" if located else "not_found"}


def extract_unit(unit, parsed, valid, observations, evidence):
    raw = parsed if isinstance(parsed, dict) else {}
    output = {**unit, "extraction_status": "received" if raw else "extraction_missing"}
    issues = []
    for field in ("narrative", "plan", "targets", "judgments", "final_judgments"):
        expected = dict if field in ("narrative", "plan") else list
        if not isinstance(raw.get(field), expected):
            issues.append(f"invalid_{field}")

    def checked(item, source, ref, text):
        cites = citations(item.get("quotes"), source, ref)
        informative = bool(text)
        return {"citations": cites, "valid": (not informative and not cites) or
                (bool(cites) and all(c["matches"] for c in cites))}

    narrative = raw.get("narrative") if isinstance(raw.get("narrative"), dict) else {}
    plan = raw.get("plan") if isinstance(raw.get("plan"), dict) else {}
    for name, item in (("narrative", narrative), ("plan", plan)):
        output[name] = {"text": string(item.get("text")), **checked(
            item, unit["text"], unit["id"], string(item.get("text")) or string(item.get("why")))}
    output["plan"].update({"why": string(plan.get("why")), **valid_needs(plan.get("needs"), valid)})
    output["targets"] = [{"object": string(t.get("object")), "limits": string(t.get("limits")),
                          **valid_needs(t.get("needs"), valid)} for t in records(raw.get("targets"))]
    if output["targets"] and not unit["queries"]:
        issues.append("targets_without_tool_action")
    for field, source, label in (("judgments", unit["text"], "J"), ("final_judgments", unit["answer"], "FJ")):
        entries = []
        for index, item in enumerate(records(raw.get(field)), 1):
            text = string(item.get("text"))
            hint = string(item.get("source_hint")) if label == "J" else ""
            hint_is_literal = bool(literal_spans(hint, source))
            judgment = {"id": f"{unit['id']}/{label}{index}", "unit": unit["id"], "text": text,
                        "object": string(item.get("object")), **valid_needs(item.get("needs"), valid),
                        **checked(item, source, unit["id"] + ("/answer" if label == "FJ" else ""), text)}
            judgment["valid"] = bool(text and judgment["valid"] and (label != "FJ" or unit["kind"] == "final"))
            judgment["source_hint"] = {"text": hint, "status": "literal" if hint_is_literal else
                                       "not_literal" if hint else "not_expressed"}
            judgment["lookup"] = lookup({**judgment, "source_hint": hint if hint_is_literal else ""},
                                        unit["visible_through"], observations, evidence)
            entries.append(judgment)
        output[field] = entries
    output["issues"] = issues
    return output


def build_m2(trace, needs, stop, evidence_by_call, cognition_by_unit):
    valid = set(baseline.need_ids(needs))
    units = legacy_units(trace, stop)
    observations = observation_rows(trace)
    evidence = [item for call, row in observations.items() for item in
                evidence_records(call, evidence_by_call.get(call), row["firings"], valid)]
    by_unit = {u["id"]: extract_unit(u, cognition_by_unit.get(u["id"]), valid, observations, evidence)
               for u in units}
    requirements = {n["id"]: {"text": n["text"], "evidence_ids": [], "judgment_ids": [], "action_ids": []}
                    for n in needs.get("needs", [])}
    objects = defaultdict(lambda: {"evidence_ids": [], "judgment_ids": []})
    judgments = [j for u in by_unit.values() for j in u["judgments"] + u["final_judgments"]]
    for field, entries in (("evidence_ids", evidence), ("judgment_ids", judgments)):
        for item in entries:
            for need in item["needs"]:
                requirements[need][field].append(item["id"])
            if item["object"]:
                objects[item["object"]][field].append(item["id"])
    for u in by_unit.values():
        for need in {n for target in u["targets"] for n in target["needs"]}:
            requirements[need]["action_ids"].extend(q["id"] for q in u["queries"])
    presentation = []
    for i, stage in enumerate(trace["stages"]):
        call = stage["n"]
        ids = [e["id"] for e in evidence if e["call"] == call]
        status = "recorded"
        firings = observations[call]["firings"]
        if call not in evidence_by_call:
            status = "extraction_missing"
        elif not firings:
            status = "no_archived_documents"
        elif all(f["status"].startswith("repeat_") for f in firings):
            status = "repeat_only"
        elif all(not f["text"] for f in firings):
            status = "return_text_unavailable"
        elif not ids:
            status = "no_evidence_extracted"
        presentation.append({"call": call, "planning_unit": units[i]["id"],
                             "understanding_unit": units[i+1]["id"] if i+1 < len(units) else None,
                             "evidence_ids": ids, "evidence_status": status})
    terminal = {"submitted": trace["final"]["submitted"], "stop": stop,
                "terminal_unit": units[-1]["id"] if units and units[-1]["kind"] != "tool" else None}
    return {"trajectory": trace["id"], "question": trace["question"], "frozen_needs": needs,
            "scope": "archived_rendering_without_native_token_or_subcall_return_verification",
            "units": by_unit, "observations": observations, "evidence": evidence,
            "presentation": presentation, "requirements": requirements, "object_surface_index": dict(objects),
            "terminal": terminal}


def render_chain(ledger, include_indices=True):
    lines = [f"# {ledger['trajectory']}", "", ledger["question"], "",
             baseline.needs_text(ledger["frozen_needs"]), "",
             "| 步 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |",
             "| --- | --- | --- | --- | --- |"]
    evidence = {e["id"]: e for e in ledger["evidence"]}
    for row in ledger["presentation"]:
        unit = ledger["units"][row["planning_unit"]]
        after = ledger["units"].get(row["understanding_unit"])
        plan = unit["plan"]
        found = [f"{e['id']} {e['object']} {e['note']}" + ("（引文未定位）" if not e["valid"] else "")
                 for e in (evidence[eid] for eid in row["evidence_ids"])]
        actual = [q["query"] for q in unit["queries"]]
        actual.extend(f"{t['object']} {','.join(t['needs'])} {t['limits']}" for t in unit["targets"])
        understand = ("没有后续处理机会" if after is None else
                      f"{after['id']} {after['narrative']['text']}" if after["narrative"]["text"]
                      else f"{after['id']} {after['extraction_status']}")
        fields = [str(row["call"]), unit["id"] + " " + " ".join(filter(None, (plan["why"], plan["text"]))),
                  "；".join(actual), "；".join(found) or row["evidence_status"], understand]
        lines.append("| " + " | ".join(baseline.cell(f) for f in fields) + " |")
    lines += ["", f"终止 {json.dumps(ledger['terminal'], ensure_ascii=False)}"]
    if ledger["terminal"]["submitted"]:
        lines += ["", "正式作答", "", ledger["units"]["F"]["answer"]]
    if include_indices:
        lines += ["", "## 按需求组织的账本", ""]
        for need, item in ledger["requirements"].items():
            lines.append(f"- {need} {item['text']}。证据 {', '.join(item['evidence_ids']) or '—'}。"
                         f"认知 {', '.join(item['judgment_ids']) or '—'}。行动 {', '.join(item['action_ids']) or '—'}。")
    return "\n".join(lines) + "\n"


def check_m3(ledger, parsed):
    units = ledger["units"]
    ev = {e["id"]: e for e in ledger["evidence"]}
    jud = {j["id"]: j for u in units.values() for j in u["judgments"] + u["final_judgments"]}
    actions = {q["id"]: u["id"] for u in units.values() for q in u["queries"]}
    sources = {f["id"]: (f["text"], f["call"], "observation") for row in ledger["observations"].values()
               for f in row["firings"] if f["text"]}
    sources.update({uid: (u["text"], u["visible_through"], "generation") for uid, u in units.items()})
    if "F" in units:
        sources["F/answer"] = (units["F"]["answer"], units["F"]["visible_through"], "generation")
    result = {}
    for key in ("events", "states"):
        checked = []
        for item in records(parsed.get(key)):
            issues = []
            stage = item.get("stage")
            unit = units.get(stage) if isinstance(stage, str) else None
            if not unit:
                issues.append("unknown_stage")
            if key == "events" and item.get("type") not in ("P", "E", "O", "W"):
                issues.append("unknown_type")
            if item.get("verdict") not in ("成立", "不成立", "无法确定"):
                issues.append("invalid_verdict")
            for name, index in (("needs", ledger["requirements"]), ("evidence_ids", ev),
                                ("judgment_ids", jud), ("action_ids", actions)):
                ids = item.get(name)
                if not isinstance(ids, list) or any(not isinstance(i, str) or i not in index for i in ids):
                    issues.append(f"unknown_{name}")
            if unit:
                def listed(name):
                    value = item.get(name)
                    return value if isinstance(value, list) else []

                visible = unit["visible_through"] + (1 if item.get("type") == "P" and item.get("mode") == "acquire"
                                                     and unit["kind"] == "tool" else 0)
                if any(ev[i]["call"] > visible for i in listed("evidence_ids") if isinstance(i, str) and i in ev):
                    issues.append("future_evidence")
                if item.get("type") == "W" and any(actions.get(i) != stage for i in listed("action_ids")
                                                   if isinstance(i, str)):
                    issues.append("action_stage_mismatch")
                if item.get("type") == "O" and item.get("verdict") == "成立" and (
                        not item.get("opportunity_id") or item.get("later_used") is not False):
                    issues.append("unresolved_opportunity")
                if item.get("type") == "P" and item.get("mode") not in ("acquire", "confirm"):
                    issues.append("invalid_progress_mode")
                if item.get("type") == "P" and item.get("mode") == "confirm" and item.get("verdict") == "成立" \
                        and not any(isinstance(j, str) and jud.get(j, {}).get("unit") == stage
                                    for j in listed("judgment_ids")):
                    issues.append("confirmation_without_stage_judgment")
            quotes = []
            for reference in records(item.get("quotes")):
                ref = reference.get("source")
                source = sources.get(ref) if isinstance(ref, str) else None
                spans = literal_spans(reference.get("text"), source[0]) if source else []
                if not spans:
                    issues.append("unmatched_m3_quote")
                quotes.append({"source": ref, "matches": spans})
            if item.get("verdict") == "成立" and not quotes:
                issues.append("no_m3_quote")
            checked.append({**item, "issues": list(dict.fromkeys(issues)), "checked_quotes": quotes})
        result[key] = checked
    result["schema_valid"] = all(isinstance(parsed.get(key), list) for key in ("events", "states"))
    return result
