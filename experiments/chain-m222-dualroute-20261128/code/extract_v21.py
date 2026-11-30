"""v21 T and D schema changes over the v20.1 extraction routines."""
from ledger_v201 import (UNKNOWN, query_actions, open_signature, usable, phrase_in, norm, words, key,
                         records, unique, same, literal_phrase_in, overlapping_targets, clean_document,
                         ANONYMOUS_AUTHOR, D_GENERIC, document_generic, new_document, D_EFFECTS,
                         GENERIC, STOP)
from upstream_v214 import span_in_order

T_GENERIC = GENERIC | set("driver athlete winner champion injury illness disease accident incident knee leg head arm hand back "
                          "season month number name occupation role search keyword topic date time years numbers".split())


def usable_target(name):
    core = words(name)
    return usable(name) and any(w.isalpha() and w not in T_GENERIC and w not in STOP for w in core)


def space_case(text):
    return " ".join(text.casefold().split())


def run_t(case, step, history, judge, prompt):
    queries, opens = query_actions(step)
    number = step["step"]
    action = "mixed" if queries and opens else "open" if opens else "search" if queries else "other"
    output = dict(action=action, queries=queries, opens=opens, targets=[], repeat_of=None, self_constraints=[],
                  audit=dict(outside_query_objects=0, filtered_objects=0, duplicate_targets=0,
                             capped_targets=0, self_constraints_filtered=0))
    raw = None
    if opens and not queries:
        output["targets"] = [dict(object=o["doc"], role=None, conditions=[]) for o in opens]
        if all(norm(o["doc"]) not in {"", "none", "null", "unknown"} for o in opens):
            output["repeat_of"] = next((r["step"] for r in reversed(history)
                                        if r["action"] == "open" and open_signature(r["opens"]) == open_signature(opens)), None)
    if not queries:
        return output, raw

    raw = judge("T", prompt, dict(conditions=case["conditions"], queries=queries,
                                 prior=[{k: r[k] for k in ("step", "queries", "targets")} for r in history
                                        if r["action"] in {"search", "mixed"}]), f"{number}/T")
    condition_ids = {c["id"] for c in case["conditions"]}
    roles = {c["role"] for c in case["conditions"]}
    output["query_scope"] = (raw or {}).get("query_scope")
    for target in records(raw, "targets"):
        obj = target.get("object")
        if usable_target(obj):
            if not any(phrase_in(obj, query) for query in queries):
                output["audit"]["outside_query_objects"] += 1
                continue
            elif phrase_in(obj, case["question"]):
                output["audit"]["filtered_objects"] += 1
                continue
        elif obj != UNKNOWN:
            output["audit"]["filtered_objects"] += int(bool(obj) and obj != UNKNOWN)
            continue
        cond = target.get("conditions")
        picked = unique(c for c in cond if isinstance(c, str) and c in condition_ids) if isinstance(cond, list) else []
        role = target.get("role")
        role = role if isinstance(role,str) and role in roles else None
        row = dict(object=obj.strip(), role=role, conditions=picked)
        if any(same(obj,t["object"]) for t in output["targets"]):
            output["audit"]["duplicate_targets"] += 1
        elif len(output["targets"]) >= 4:
            output["audit"]["capped_targets"] += 1
        else:
            output["targets"].append(row)
    if not output["targets"]:
        output["targets"] = [dict(object=UNKNOWN,role=None,conditions=[])]
    if (raw or {}).get("_fallback"):
        return output, raw
    known = [t["object"] for t in output["targets"]]
    for constraint in records(raw, "self_constraints"):
        term = norm(constraint.get("term"))
        kind = constraint.get("kind")
        if (not term or not words(term) or not isinstance(kind, str) or not kind.strip()
                or not any(literal_phrase_in(term, query) for query in queries)
                or any(same(term, obj) for obj in known)):
            output["audit"]["self_constraints_filtered"] += 1
            continue
        row = dict(term=constraint["term"].strip(), kind=kind.strip())
        if not any(norm(item["term"]) == term for item in output["self_constraints"]):
            output["self_constraints"].append(row)
    previous = (raw or {}).get("repeat_of")
    if type(previous) is int:
        allowed = [r["step"] for r in history if r["action"] in {"search","mixed"}
                   and overlapping_targets(output["targets"], r["targets"])]
        if previous in allowed:
            output["repeat_of"] = allowed[-1]
    if output["repeat_of"] is None:
        output["repeat_of"] = next((r["step"] for r in reversed(history)
                                    if r["queries"] == queries and open_signature(r["opens"]) == open_signature(opens)), None)

    return output, raw


def collect_d(case, step, judge, prompt, pool, *, structural=False):
    valid = {c["id"]:c.get("role") for c in case["conditions"]}
    roles = {r for r in valid.values() if r}
    queries, opens = query_actions(step)
    step_query = dict(searches=queries, opens=opens)

    def one(pair):
        pos, doc = pair
        docid = str(doc["doc"])
        header, sentences, original_count, known_author = clean_document(doc["text"],docid)
        by_id = {s["id"]:s["text"] for s in sentences}
        raw = judge("D", prompt, dict(conditions=case["conditions"], step_query=step_query,
                                     document=dict(id=docid, header=header, sentences=sentences)), f'{step["step"]}/D{pos}')
        audit = dict(proposed=0,id_candidates=0,restored=0,invalid_sent_ids=0,invalid_object=0,over_limit=0,
                     anonymous_title_fallback=0,invalid_condition_effect=0,d_sent_truncated=0,bare_name_filtered=0,
                     cross_role_support_demoted=0,cross_role_negation_demoted=0,
                     missing_requires=0,invalid_conflict_span=0,d_input_removed=original_count-len(sentences))
        if structural:
            audit.update(ellipsis_denials_restored=0,anonymous_cross_role_exempt=0)
        kept = []
        for rank, f in enumerate(records(raw, "facts"), 1):
            audit["proposed"] += 1
            if rank > 5:
                audit["over_limit"] += 1
                continue
            audit["id_candidates"] += 1
            ids = f.get("sent_ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i in by_id for i in ids):
                audit["invalid_sent_ids"] += 1
                continue
            audit["restored"] += 1
            obj = f.get("object")
            anonymous=False
            if key(obj) in ANONYMOUS_AUTHOR or (not known_author and document_generic(obj)):
                obj = header["author"] if known_author else header["default_object"]
                audit["anonymous_title_fallback"] += 1
                anonymous=structural and not known_author
            if obj != header["default_object"] and (not usable(obj) or key(obj) in D_GENERIC or document_generic(obj)):
                audit["invalid_object"] += 1
                continue
            ordered = sorted(set(ids), key=lambda i: int(i[1:]))
            if len(ordered) > 6:
                audit["d_sent_truncated"] += 1
                ordered = ordered[:6]
            spans = [by_id[i] for i in ordered]
            quote = ("".join(spans) if all(int(b[1:]) == int(a[1:])+1 for a,b in zip(ordered,ordered[1:]))
                     else "\n".join(spans))
            links = []
            role = f.get("role")
            role = role if isinstance(role,str) and role in roles else None
            for c in records(f, "conditions"):
                cid = c.get("id")
                if not isinstance(cid, str) or cid not in valid:
                    continue
                effect = c.get("effect")
                if not isinstance(effect, str) or effect not in D_EFFECTS:
                    audit["invalid_condition_effect"] += 1
                    continue
                reasons = []
                if effect in ("支持","否定") and valid[cid] is not None and role != valid[cid]:
                    if anonymous:
                        audit["anonymous_cross_role_exempt"]+=1
                    else:
                        reason = "cross_role_support_demoted" if effect=="支持" else "cross_role_negation_demoted"
                        reasons.append(reason)
                link = {"id":cid,"effect":effect}
                if effect=="否定":
                    conflict_span,requires = c.get("conflict_span"),c.get("requires")
                    link.update(conflict_span=conflict_span,requires=requires)
                    if not isinstance(requires,str) or not requires.strip():
                        reasons.append("missing_requires")
                    verbatim=isinstance(conflict_span,str) and bool(space_case(conflict_span)) and (
                        space_case(conflict_span) in space_case(quote))
                    ellipsis=structural and not verbatim and span_in_order(conflict_span,quote)
                    if not verbatim and not ellipsis:
                        reasons.append("invalid_conflict_span")
                    if ellipsis and not reasons:
                        audit["ellipsis_denials_restored"]+=1
                for reason in reasons:
                    audit[reason] += 1
                if reasons:
                    link.update(original_effect=effect,effect="线索",downgrade=reasons)
                if link not in links:
                    links.append(link)
            if (qw := set(words(quote))) and qw <= set(words(obj)):
                audit["bare_name_filtered"] += 1
                continue
            saved=dict(id=f'{step["step"]}.{pos}.{rank}', doc=docid, object=obj.strip(),
                             source_step=step["step"], sent_ids=ordered, spans=spans,
                             quote=quote, conditions=links, role=role, document_index=pos,
                             doc_meta={k:header[k] for k in ("title","date")})
            if anonymous:
                saved["anonymous_default"]=True
            kept.append(saved)
        return dict(doc=docid,doc_meta=header,raw=raw,facts=kept,audit=audit,sentence_count=len(sentences))

    pairs = [(i, d) for i, d in enumerate(step["docs"], 1) if new_document(d)]
    calls = list(pool.map(one, pairs))
    return [f for c in calls for f in c["facts"]], calls
