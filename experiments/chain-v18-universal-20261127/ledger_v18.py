"""Dataset-independent T/D/Q/V ledger over normalized trajectory rows."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import re
import unicodedata

UNKNOWN = "未知"
STOP = set("the an a and or of for to from with at on in by which what who where when is was were be are it its their this that".split())
GENERIC = set("author writer inventor artisan candidate person man woman wife husband spouse someone city place country year date company organization organisation institution book title document source result object individual subject item event product device actor actress researcher".split())
GENERIC |= {"作者", "候选人", "某人", "妻子", "丈夫", "城市", "地点", "机构", "文档", "对象", "年份"}
DOC_ID = re.compile(r"(?:[\w.-]+:[0-9][\w.-]*|doc(?:ument)?\s*(?:id\s*)?[:# ]\s*\S+|\[?\d+\]?)", re.I)
DATE = re.compile(r"(?:\d{1,4}[-/.]\d{1,2}(?:[-/.]\d{1,4})?|\d{4}年代?|\d+(?:年|月|日)|\d{3,4}s)")
MISSING = re.compile(r"\b(?:still need to|need to (?:check|find|verify|confirm|search)|not (?:yet )?(?:found|confirmed)|"
                     r"no (?:mention|information|evidence)|(?:cannot|could not|did not) find|"
                     r"(?:can't|couldn't|didn't|haven't) find|unclear|unverified)\b|尚未|还要核实|未找到")
POSITIVE = re.compile(r"✓|✔|\b(?:all clues match|clue satisfied|condition satisfied|confirmed|fits|matches)\b|符合|已满足")
NEGATIVE = re.compile(r"\b(?:contradict\w*|conflict\w*|mismatch\w*|inconsistent|instead of|"
                      r"(?:do(?:es)?n't|do(?:es)? not|didn't|did not) (?:match|fit|meet)|never)\b|不符|冲突|矛盾")
META = re.compile(r"^\s*[^\W\d][^\n:：]{0,30}[:：][ \t]", re.UNICODE)
SENTENCE_BREAK = re.compile(r'[.!?]+[”’"\')\]]*(?=\s|$)|[。！？]+[”’"\')\]]*')
OPEN_TEXT = re.compile(r"^\s*(open|read|page|scroll)\s+(.+?)\s*$", re.I)
OFFSET = re.compile(r"^(.+?)\s+(?:offset|page)\s*[:=]?\s*([+-]?\d+)$", re.I)
PROPER = re.compile(r"\b[A-Z][\w’'-]*(?:\s+(?:[A-Z][\w’'-]*|of|and|de|van)){1,5}\b")
REF = re.compile(r"\b(?:doc(?:ument)?\s*(?:id\s*)?[:# ]\s*([0-9][\w.-]*)|([\w.-]+:[0-9][\w.-]*))", re.I)
LOCATOR = re.compile(r"(?:N|ANS)[1-9]\d*")


def norm(text):
    if not isinstance(text, str):
        return ""
    return " ".join(unicodedata.normalize("NFKC", text).casefold().replace("’", "'").split())


def words(text):
    return re.findall(r"[^\W_]+", norm(text))


def key(text):
    return " ".join(words(text))


def same(a, b):
    x, y = words(a), words(b)
    if not x or not y:
        return False
    if x == y:
        return True
    return len(x) >= 2 and len(y) >= 2 and x[0] == y[0] and x[-1] == y[-1]


def usable(name):
    n = norm(name).strip(" \"'")
    core = set(words(n)) - STOP
    if not core or core <= GENERIC:
        return False
    return not (n.startswith(("未知", "不明", "unknown", "unnamed", "unidentified", "docid"))
                or n in {"none", "null", "unresolved", "n/a"}
                or DOC_ID.fullmatch(n) or DATE.fullmatch(n))


def phrase_in(name, source):
    k = key(name)
    return bool(k) and f" {k} " in f" {key(source)} "


def records(value, field):
    data = (value or {}).get(field)
    return [row for row in data if isinstance(row, dict)] if isinstance(data, list) else []


def unique(values):
    return list(dict.fromkeys(values))


def document_sentences(text):
    """Partition the full text. Concatenating the slices reproduces the input."""
    parts = []
    for line in text.splitlines(keepends=True):
        if META.match(line):
            parts.append(line)
            continue
        offset = 0
        for m in SENTENCE_BREAK.finditer(line):
            end = m.end()
            if not line[end:].strip():
                end = len(line)
            if line[offset:end]:
                parts.append(line[offset:end])
            offset = end
        if offset < len(line):
            parts.append(line[offset:])
    return [{"id": f"S{i}", "text": part} for i, part in enumerate(parts, 1)]


def named_segments(step):
    segments = step.get("after", []) + (step.get("answer") or [])
    ids = [x["id"] for x in segments]
    if len(set(ids)) != len(ids) or not all(LOCATOR.fullmatch(i) for i in ids):
        raise ValueError("Thinking and answer segments require unique N/ANS identifiers.")
    return segments


def query_actions(step):
    searches, opens = [], []
    for query in step["query"]:
        if isinstance(query, dict):
            tool = str(query.get("tool") or query.get("name") or "").lower()
            args = query.get("arguments") or query
            if tool in {"open", "read", "page", "scroll"}:
                doc = args.get("docid", args.get("doc", args.get("id")))
                if doc is None:
                    raise ValueError("Open call has no document ID.")
                opens.append(dict(doc=str(doc), offset=args.get("offset", args.get("page", 0))))
            else:
                searches.append(str(args.get("query") or args.get("text") or ""))
            continue
        match = OPEN_TEXT.fullmatch(query)
        if match:
            tool, title = match.groups()
            suffix = OFFSET.fullmatch(title)
            if tool.casefold() == "open" or suffix or DOC_ID.fullmatch(title):
                doc, offset = suffix.groups() if suffix else (title, 0)
                opens.append(dict(doc=doc, offset=offset))
                continue
        searches.append(query)
    for call in opens:
        if str(call["offset"]).lstrip("+-").isdigit():
            call["offset"] = int(call["offset"])
    return searches, opens


def open_signature(opens):
    return sorted((norm(o["doc"]), str(o["offset"])) for o in opens)


def new_document(doc):
    return norm(doc.get("status", "new")) in {"新", "new"}


def term_mentions(segments):
    value = " ".join(p["text"] for p in segments)
    names = unique(m[0].strip() for m in PROPER.finditer(value) if usable(m[0]))[:24]
    refs = unique(m[1] or m[2] for m in REF.finditer(value))[:24]
    return value, names, refs


def doc_mentioned(doc, refs):
    return any(norm(doc) == norm(ref) for ref in refs)


def target_signature(targets):
    return sorted((key(x["object"]), tuple(sorted(set(x["conditions"])))) for x in targets)


def run_t(case, step, L, history, lines, judge, prompt):
    queries, opens = query_actions(step)
    number = step["step"]
    action = "mixed" if queries and opens else "open" if opens else "search" if queries else "other"
    output = dict(action=action, queries=queries, opens=opens, targets=[], repeat_of=None, premises=[],
                  audit=dict(outside_query_objects=0, filtered_objects=0))
    raw = None
    if opens and not queries:
        output["targets"] = [dict(object=o["doc"], conditions=[]) for o in opens]
        if all(norm(o["doc"]) not in {"", "none", "null", "unknown"} for o in opens):
            output["repeat_of"] = next((r["step"] for r in reversed(history)
                                        if r["action"] == "open" and open_signature(r["opens"]) == open_signature(opens)), None)
    if not queries:
        return output, raw

    raw = judge("T", prompt, dict(conditions=case["conditions"], queries=queries,
                                 prior=[{k: r[k] for k in ("step", "queries", "targets")} for r in history
                                        if r["action"] in {"search", "mixed"}],
                                 prior_entity_clues=lines[-40:]), f"{number}/T")
    condition_ids = {c["id"] for c in case["conditions"]}
    for target in records(raw, "targets"):
        obj = target.get("object")
        if usable(obj):
            if not any(phrase_in(obj, query) for query in queries):
                output["audit"]["outside_query_objects"] += 1
                obj = UNKNOWN
            elif phrase_in(obj, case["question"]):
                output["audit"]["filtered_objects"] += 1
                obj = UNKNOWN
        else:
            output["audit"]["filtered_objects"] += int(bool(obj) and obj != UNKNOWN)
            obj = UNKNOWN
        cond = target.get("conditions")
        picked = unique(c for c in cond if isinstance(c, str) and c in condition_ids) if isinstance(cond, list) else []
        row = dict(object=obj.strip(), conditions=picked)
        if row not in output["targets"]:
            output["targets"].append(row)
    sig = target_signature(output["targets"])
    previous = (raw or {}).get("repeat_of")
    if type(previous) is int and sig:
        allowed = [r["step"] for r in history if r["action"] in {"search","mixed"}
                   and target_signature(r["targets"]) == sig]
        if previous in allowed:
            output["repeat_of"] = allowed[-1]
    if output["repeat_of"] is None:
        output["repeat_of"] = next((r["step"] for r in reversed(history)
                                    if r["queries"] == queries and open_signature(r["opens"]) == open_signature(opens)), None)

    identified = unique([L["bet"], *L["candidates"], *L["rejected"],
                         *(x["object"] for x in output["targets"])])
    for p in records(raw, "premises"):
        quote = p.get("quote")
        if (not isinstance(quote, str) or not words(quote) or len(words(quote)) > 6
                or not any(phrase_in(quote, query) for query in queries)
                or phrase_in(quote, case["question"]) or DOC_ID.fullmatch(norm(quote))
                or any(same(quote, n) for n in identified + lines)):
            continue
        if quote.strip() not in output["premises"]:
            output["premises"].append(quote.strip())
    return output, raw


def collect_d(case, step, intent, L, mentions, judge, prompt, pool):
    valid = {c["id"] for c in case["conditions"]}
    _, names, refs = mentions
    named_targets = [t["object"] for t in intent["targets"] if usable(t["object"])]
    focus = dict(targets=named_targets, bet=L["bet"], candidates=L["candidates"],
                 rejected=L["rejected"], thinking_entities=names, thinking_document_ids=refs)

    def one(pair):
        pos, doc = pair
        sentences = document_sentences(doc["text"])
        by_id = {s["id"]: s["text"] for s in sentences}
        docid = str(doc["doc"])
        raw = judge("D", prompt, dict(conditions=case["conditions"], focus=focus,
                                     document=dict(id=docid, sentences=sentences)), f'{step["step"]}/D{pos}')
        audit = dict(proposed=0, id_candidates=0, restored=0, invalid_sent_ids=0, invalid_object=0, over_limit=0)
        kept = []
        for rank, f in enumerate(records(raw, "facts"), 1):
            audit["proposed"] += 1
            if rank > 4:
                audit["over_limit"] += 1
                continue
            audit["id_candidates"] += 1
            ids = f.get("sent_ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i in by_id for i in ids):
                audit["invalid_sent_ids"] += 1
                continue
            audit["restored"] += 1
            obj = f.get("object")
            if not usable(obj):
                audit["invalid_object"] += 1
                continue
            ordered = sorted(set(ids), key=lambda i: int(i[1:]))
            spans = [by_id[i] for i in ordered]
            links = []
            for c in records(f, "conditions"):
                cid = c.get("id")
                if isinstance(cid, str) and cid in valid and c.get("effect") in {"支持", "否定"}:
                    link = {"id": cid, "effect": c["effect"]}
                    if link not in links:
                        links.append(link)
            kept.append(dict(id=f'{step["step"]}.{pos}.{rank}', doc=docid, object=obj.strip(),
                             source_step=step["step"], sent_ids=ordered, spans=spans,
                             quote="".join(spans) if all(int(b[1:]) == int(a[1:])+1 for a,b in zip(ordered,ordered[1:]))
                             else "\n".join(spans), conditions=links, document_index=pos))
        return dict(doc=docid, raw=raw, facts=kept, audit=audit, sentence_count=len(sentences))

    pairs = [(i, d) for i, d in enumerate(step["docs"], 1) if new_document(d)]
    calls = list(pool.map(one, pairs))
    return [f for c in calls for f in c["facts"]], calls


def known_entity(fact, inventory):
    return any(same(fact["object"], name) for name in inventory)


def choose_facts(step, intent, L, current, mentions):
    current_text, _, current_refs = mentions
    after_text, _, after_refs = term_mentions(step.get("after", []))
    old_docs = {str(d["doc"]) for d in step["docs"] if not new_document(d)}
    old_pool = [f for f in L["facts"] if f["doc"] in old_docs]
    focus = [L["bet"], *L["rejected"], *(t["object"] for t in intent["targets"] if usable(t["object"]))]
    candidates = []
    counters = dict(bystander_seen=0, bystander_denied=0, bystander_insufficient=0, object_cap=0, total_cap=0)
    bystander_denied = []
    for f in current + old_pool:
        old = f["source_step"] != step["step"]
        read = (phrase_in(f["object"], after_text) or doc_mentioned(f["doc"], after_refs)) if old else (
            phrase_in(f["object"], current_text) or doc_mentioned(f["doc"], current_refs))
        if read:
            candidates.append((1, f, old))
        elif old:
            continue
        elif f["conditions"] and known_entity(f, focus):
            candidates.append((2, f, False))
        else:
            neighbors = [g for g in current + old_pool if same(f["object"], g["object"])]
            links = [c for g in neighbors for c in g["conditions"]]
            support = {c["id"] for c in links if c["effect"] == "支持"}
            counters["bystander_seen"] += 1
            if any(c["effect"] == "否定" for c in links):
                if not known_entity(f, bystander_denied):
                    counters["bystander_denied"] += 1
                    bystander_denied.append(f["object"])
            elif len(support) < 2 or not any(c["effect"] == "支持" for c in f["conditions"]):
                counters["bystander_insufficient"] += 1
            else:
                candidates.append((3, f, False))
    selected = []
    seen = set()
    for priority, f, old in sorted(candidates, key=lambda x: (x[0],
        not any(c["effect"] == "否定" for c in x[1]["conditions"]),
        -len({c["id"] for c in x[1]["conditions"]}), -x[1]["source_step"])):
        signature = (f["doc"], key(f["object"]), norm(f["quote"]))
        if signature in seen:
            continue
        if sum(same(f["object"], s["object"]) for s in selected) >= 2:
            counters["object_cap"] += 1
            continue
        if len(selected) >= 8:
            counters["total_cap"] += 1
            continue
        seen.add(signature)
        source = f'第 {f["source_step"]} 步旧文档' if old else "本步新文档"
        selected.append(f | dict(eid=f"E{len(selected)+1}", source=source, old=old, priority=priority))
    return selected, counters


def snapshot(L):
    return {k: deepcopy(L[k]) for k in ("bet", "confirmed", "rejected", "conflicts")}


def flat_evidence(f):
    return {k: f[k] for k in ("doc", "object", "quote", "conditions", "source_step")}


def conflict_line(text):
    text = norm(text)
    return not ((MISSING.search(text) or POSITIVE.search(text)) and not NEGATIVE.search(text))


def check_q(case, step, raw, evidence):
    segments = {s["id"]: s["text"] for s in named_segments(step)}
    fact_ids = {f["eid"] for f in evidence}
    cond_ids = {c["id"] for c in case["conditions"]}
    audit = dict(locator_attempted=0, locator_valid=0, locator_wrong_namespace=0, locator_unknown=0,
                 invalid_reaction=0, filtered_conflict=0)
    result = dict(reactions={}, memory=[], conflicts=[], audit=audit)

    def locate(row):
        ref = row.get("said_in")
        audit["locator_attempted"] += 1
        if isinstance(ref, str) and re.fullmatch(r"(?:E|S)\d+", ref):
            audit["locator_wrong_namespace"] += 1
        elif isinstance(ref, str) and ref in segments:
            audit["locator_valid"] += 1
            return row | dict(quote=segments[ref])
        else:
            audit["locator_unknown"] += 1
        return None

    for r in records(raw, "reactions"):
        eid, label = r.get("id"), r.get("reaction")
        if not isinstance(eid, str) or eid not in fact_ids or eid in result["reactions"]:
            audit["invalid_reaction"] += 1
            continue
        if label == "没提" and r.get("said_in") is None:
            result["reactions"][eid] = r
        elif label in ("采纳", "否定", "发现冲突"):
            located = locate(r)
            if located and (label != "发现冲突" or conflict_line(located["quote"])):
                result["reactions"][eid] = located
            elif located:
                audit["filtered_conflict"] += 1
        else:
            audit["invalid_reaction"] += 1
    for field, dest in (("new_memory_claims", "memory"), ("new_true_conflicts", "conflicts")):
        for r in records(raw, field):
            located = locate(r)
            if not located or not usable(r.get("object")) or not isinstance(r.get("condition"), str) or r["condition"] not in cond_ids:
                continue
            if dest == "conflicts" and not conflict_line(located["quote"]):
                audit["filtered_conflict"] += 1
                continue
            result[dest].append(located)
    result["missing_reactions"] = sorted(fact_ids - result["reactions"].keys())
    return result


def has_pair(rows, obj, cid):
    return any(same(x["object"], obj) and x["condition"] == cid for x in rows)


def update(case, step, intent, L, facts, evidence, raw, q, judge, prompt):
    num, prior = step["step"], L["bet"]
    events, missed, calls = [], [], []
    sections = named_segments(step)
    segment_positions = {s["id"]: i for i, s in enumerate(sections)}
    transcript = " ".join(s["text"] for s in sections)
    bet = (raw or {}).get("bet", prior)
    if not usable(bet):
        bet = prior if intent["action"] == "open" else None
    elif not same(prior, bet) and not phrase_in(bet, transcript):
        bet = prior

    def event(kind, obj, **extra):
        e = dict(type=kind, object=obj, step=num, **extra)
        events.append(e)
        return e

    def clear(obj, because, condition=None):
        for conflict in L["conflicts"][:]:
            if same(obj, conflict["object"]) and (condition is None or condition == conflict["condition"]):
                L["conflicts"].remove(conflict)
                event("冲突解除", obj, condition=conflict["condition"], reason=because, opened=conflict["step"])

    def add_conflict(obj, cid, item):
        if not has_pair(L["conflicts"], obj, cid):
            e = event("冲突", obj, condition=cid, quote=item["quote"], said_in=item["said_in"])
            L["conflicts"].append(e.copy())

    docs = L["facts"] + facts
    targeted = [t["object"] for t in intent["targets"] if usable(t["object"])]
    for obj in targeted + [bet]:
        if usable(obj) and not any(same(obj, x) for x in L["candidates"]):
            L["candidates"].append(obj)
            event("新候选", obj)
    if prior and bet and not same(prior, bet):
        event("切换对象", bet, previous=prior)
        clear(prior, "切换对象")

    rejections = []
    for f in evidence:
        item = q["reactions"].get(f["eid"], {})
        label, obj = item.get("reaction"), f["object"]
        if label == "采纳":
            for link in f["conditions"]:
                cid = link["id"]
                if link["effect"] != "支持":
                    continue
                if not has_pair(L["confirmed"], obj, cid):
                    e = event("回头采纳" if f["old"] else "确认", obj, condition=cid, fact=f["id"],
                              source_step=f["source_step"], said_in=item["said_in"], quote=item["quote"])
                    L["confirmed"].append(e.copy())
                clear(obj, "采纳文档支持", cid)
        elif label == "没提" and not f["old"] and not known_entity(f, [x["object"] for x in missed]):
            missed.append(f)
        elif label == "否定":
            rejections.append((obj, item))
        elif label == "发现冲突":
            for link in f["conditions"]:
                if link["effect"] == "否定":
                    add_conflict(obj, link["id"], item)

    for item in q["conflicts"]:
        if item.get("explicit_abandon") is True:
            rejections.append((item["object"], item))
        else:
            add_conflict(item["object"], item["condition"], item)

    seen_rejections = []
    for obj, item in rejections:
        if any(same(obj, x) for x in seen_rejections):
            continue
        seen_rejections.append(obj)
        pos = segment_positions[item["said_in"]]
        context = sections[pos:pos+2]
        e = event("否定", obj, quote=item["quote"], said_in=item["said_in"], reason=item.get("reason"))
        if not any(same(obj, name) for name in L["rejected"]):
            L["rejected"].append(obj)
        L["candidates"] = [x for x in L["candidates"] if not same(x, obj)]
        clear(obj, "明确否定")
        if same(bet, obj):
            bet = None
        raw_v = judge("V", prompt, dict(conditions=case["conditions"], object=obj, reason=item.get("reason"),
                    context=context, facts=[flat_evidence(f) for f in docs if same(f["object"], obj)]),
                    f"{num}/V{len(calls)+1}")
        verdict = (raw_v or {}).get("verdict")
        e["verdict"] = verdict if verdict in {"成立", "不成立", "说不清"} else None
        calls.append(dict(object=obj, said_in=item["said_in"], context=context, raw=raw_v, verdict=e["verdict"]))

    for item in q["memory"]:
        obj, cid = item["object"], item["condition"]
        if has_pair(L["confirmed"], obj, cid) or has_pair(L["memory"], obj, cid):
            continue
        if any(same(f["object"], obj) and {"id": cid, "effect": "支持"} in f["conditions"] for f in docs):
            continue
        e = event("记忆主张", obj, condition=cid, quote=item["quote"], said_in=item["said_in"])
        L["memory"].append(e.copy())
    L["bet"] = bet
    L["facts"].extend(facts)
    return events, missed, calls


def run_chain(case, judge, prompts, *, pool=None):
    if pool is None:
        with ThreadPoolExecutor(max_workers=5) as workers:
            return run_chain(case, judge, prompts, pool=workers)
    L = dict(bet=None, confirmed=[], rejected=[], conflicts=[], memory=[], candidates=[], facts=[])
    rows, history, clues = [], [], []
    ask = next((c["text"] for c in case["conditions"] if c["id"] == "A"), case["question"])
    for step in case["steps"]:
        n = step["step"]
        intent, raw_t = run_t(case, step, L, history, clues, judge, prompts["T"])
        segments = named_segments(step)
        mentions = term_mentions(segments)
        facts, d_calls = collect_d(case, step, intent, L, mentions, judge, prompts["D"], pool)
        evidence, review = choose_facts(step, intent, L, facts, mentions)
        body = dict(asked=dict(description=ask, answer_type=case.get("answer_type")), conditions=case["conditions"],
                    ledger=snapshot(L), evidence=[flat_evidence(f) | dict(id=f["eid"], source=f["source"]) for f in evidence],
                    thinking=step.get("after", []), submitted=step.get("answer") or [])
        raw_q = judge("Q", prompts["Q"], body, f"{n}/Q")
        q = check_q(case, step, raw_q, evidence)
        changes, missed, v_calls = update(case, step, intent, L, facts, evidence, raw_q, q, judge, prompts["V"])
        parsed = dict(bet=L["bet"], repeat_of=intent["repeat_of"],
                      turn_types=unique(c["type"] for c in changes), missed=[f["id"] for f in missed])
        rows.append(dict(step=n, intent=intent, got=facts, evidence=evidence, state_changes=changes,
                         unheeded=missed, ledger_after=snapshot(L), calls=dict(T=raw_t, D=d_calls, Q=raw_q, V=v_calls),
                         parsed=parsed, audit=review, verified_q=q))
        history.append(dict(step=n, **intent))
        clues.extend(x for x in [*(f["object"] for f in facts),
                                *(m[0].strip() for d in step["docs"] if new_document(d)
                                  for m in PROPER.finditer(d["text"]) if usable(m[0]))] if x not in clues)
    return rows
