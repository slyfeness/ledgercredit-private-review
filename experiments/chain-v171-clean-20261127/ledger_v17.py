"""Single-object ledger. The Judge reads, and the program verifies and records."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import re
import unicodedata

UNKNOWN = "未知"
STOP = set("a an the for of from to in by and or on at as was is were are he she it his her its that this with".split())
GENERIC = re.compile(
    r"(?:the |a |an )?(?:author|writer|actress|actor|candidate|person|woman|man|wife|husband|subject|"
    r"organization|international organization|institution|city|place|name|individual|answer|"
    r"candidate name|not known|not yet identified|uncertain|unclear|undetermined|"
    r"(?:author|person|admiral|commander|candidate|teacher|woman|actor|actress)'s (?:wife|husband|age|name))", re.I
)
DOC = re.compile(r"^(?:\[?\d+\]?|doc\s*(?:id|#|:)\s*[^\s]*|(?:wiki[\w.-]*|docid|doc)\s*:\s*\S+)$", re.I)
WRONG_BET = re.compile(r"\b(?:award|awards|oscar|oscars|grammy|grammys|olympics|olympic games|"
                       r"championship|championships|world cup|tournament|league of legends|grand prix|"
                       r"fifa|nba finals|trophy|literary prize|nobel prize|pulitzer prize)\b", re.I)
MISSING = re.compile(r"\b(?:still need to|need to (?:find|verify|check|confirm|search|look)|not finding|"
                     r"(?:can't|cannot|couldn't|didn't|haven't|hasn't|wasn't able to) find|"
                     r"(?:not yet |not |un)confirmed|no (?:mention|information|evidence)|"
                     r"remains unclear|whether|need more (?:information|evidence))\b", re.I)
CONTRARY = re.compile(r"\b(?:contradict\w*|conflict\w*|mismatch\w*|inconsistent|ruled out|"
                      r"not (?:a match|the same|possible|consistent|meet|match)|"
                      r"(?:doesn't|does not|didn't|did not|wouldn't|would not) (?:match|fit|meet)|"
                      r"never|instead of)\b", re.I)
PATTERN = re.compile(r"[^\W_]+", re.UNICODE)


def norm(text):
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKC", text).casefold().translate(str.maketrans("’‘“”‐‑–—", "''\"\"----"))
    return " ".join(text.split())


def words(text):
    return PATTERN.findall(norm(text))


def key(text):
    return "".join(words(text))


def same(left, right):
    a, b = words(left), words(right)
    if not a or not b:
        return False
    if "".join(a) == "".join(b):
        return True
    if len(a) >= 2 and len(b) >= 2 and a[0] == b[0] and a[-1] == b[-1]:
        return True
    if min(len(a), len(b)) == 1:
        short, long = (a, b) if len(a) == 1 else (b, a)
        return len(short[0]) >= 4 and short[0] in (long[0], long[-1])
    return False


def quoted(quote, text):
    q = norm(quote)
    return bool(q) and q in norm(text)



def quote_projection(text, ignore_punctuation=False):
    """Return searchable characters and their source offsets."""
    chars, offsets = [], []
    punctuation = str.maketrans("’‘“”‐‑–—", "''\"\"----")
    for m in re.finditer(r".[\u0300-\u036f]*", text, re.S):
        normalized = unicodedata.normalize("NFKC", m[0]).casefold().translate(punctuation)
        for ch in normalized:
            if ch.isspace():
                if ignore_punctuation or not chars or chars[-1] == " ":
                    continue
                ch = " "
            if ignore_punctuation and unicodedata.category(ch).startswith("P"):
                continue
            chars.append(ch)
            offsets.append(m.span())
    return "".join(chars), offsets


def resolve_quote(quote, doc_text):
    """Resolve a quote to one continuous original document span."""
    if not isinstance(quote, str) or not quote.strip():
        return None
    projected, offsets = quote_projection(doc_text)
    exact, _ = quote_projection(quote)
    exact = exact.strip()
    if not exact:
        return None
    start = projected.find(exact)
    if start >= 0:
        return doc_text[offsets[start][0]:offsets[start + len(exact) - 1][1]]

    pieces = [s.strip() for s in re.split(r"\.{3,}|…+", quote) if s.strip()]
    has_ellipsis = bool(re.search(r"\.{3,}|…+", quote))
    loose, loose_offsets = quote_projection(doc_text, ignore_punctuation=True)
    search, _ = quote_projection(quote, ignore_punctuation=True)
    if search and not has_ellipsis:
        start = loose.find(search)
        if start >= 0:
            left, right = loose_offsets[start][0], loose_offsets[start + len(search) - 1][1]
            if unicodedata.category(quote.rstrip()[-1]).startswith("P"):
                if right < len(doc_text) and unicodedata.category(doc_text[right]).startswith("P"):
                    right += 1
            return doc_text[left:right]

    if not has_ellipsis or not pieces or any(len(s) < 10 for s in pieces):
        return None
    parts = [quote_projection(s)[0].strip() for s in pieces]
    first = projected.find(parts[0])
    while first >= 0:
        end = first + len(parts[0])
        for part in parts[1:]:
            pos = projected.find(part, end)
            if pos < 0:
                break
            end = pos + len(part)
        else:
            left, right = offsets[first][0], offsets[end - 1][1]
            if right - left <= 400:
                return doc_text[left:right]
        first = projected.find(parts[0], first + 1)
    return None


def mentioned(name, text):
    if is_unknown(name):
        return False
    name_key = words(name)
    haystack = words(text)
    return any(haystack[i:i + len(name_key)] == name_key for i in range(len(haystack)))


def is_unknown(name, *, as_bet=False):
    name = norm(name).strip(" .'\"")
    if not name or name.startswith(("未知", "不明", "unknown", "docid", "wiki25:")):
        return True
    if name in {"none", "null", "n/a", "?", "某人", "作者", "妻子", "某地", "未确定"}:
        return True
    return bool(DOC.fullmatch(name) or GENERIC.fullmatch(name) or (as_bet and WRONG_BET.search(name)))


def items(raw, field):
    value = raw.get(field) if isinstance(raw, dict) else None
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def list_field(raw, field):
    value = raw.get(field) if isinstance(raw, dict) else None
    return value if isinstance(value, list) else []


def filter_premises(premises, question, prior_docs, names, query):
    question_and_docs = (question, *prior_docs) if isinstance(prior_docs, list) else (question, prior_docs)
    known = set(w for text in question_and_docs for w in words(text))
    blocked = {key(x) for x in names}
    result = []
    for item in premises:
        quote = item.get("quote")
        tok = words(quote)
        significant = [w for w in tok if w not in STOP]
        if not quoted(quote, query) or not significant or key(quote) in blocked:
            continue
        if is_unknown(quote) or len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", quote)) > 6:
            continue
        if len(re.findall(r"[\u3400-\u9fff]", quote)) > 25:
            continue
        if any(quoted(quote, text) for text in question_and_docs):
            continue
        if sum(w in known for w in significant) / len(significant) >= 0.7:
            continue
        result.append(dict(quote=quote, what=item.get("what") or ""))
    return result


def new_ledger():
    return dict(bet=None, candidates=[], confirmed=[], rejected=[], conflicts=[], premises=[], facts=[])


def project(fact):
    return {k: fact[k] for k in ("id", "doc", "object", "quote", "conditions", "strength") if k in fact}


def history_terms(docs, query):
    """Short hints for T. Program-side premise checks still use the entire prior return."""
    wanted = set(words(query)) - STOP
    relevant, other = [], []
    seen = set()
    for doc in reversed(docs):
        phrases = [doc.get("title", "")] + re.findall(
            r"\b[A-Z][\w'’-]+(?:\s+[A-Z][\w'’-]+){1,4}\b", doc["text"])
        for phrase in phrases:
            normalized = key(phrase)
            if normalized and normalized not in seen and len(phrase) <= 65:
                seen.add(normalized)
                (relevant if set(words(phrase)) & wanted else other).append(phrase)
    return (relevant + other)[:32]


def target_equivalent(left, right):
    def compatible(x, y):
        a, b = set(x["conditions"]), set(y["conditions"])
        name_equal = (x["object"] == y["object"] == UNKNOWN or same(x["object"], y["object"]))
        return name_equal and (a == b or bool(a & b and len(a & b) * 2 >= len(a | b)))

    return (bool(left) and bool(right) and
            all(any(compatible(x, y) for y in right) for x in left) and
            all(any(compatible(x, y) for x in left) for y in right))


def run_t(case, st, L, past, docs, judge, prompts):
    step = st["step"]
    raw = judge("T", prompts["T"], {
        "question": case["question"], "conditions": case["conditions"], "queries": st["query"],
        "prior_queries": past, "prior_premises": L["premises"],
        "prior_return_terms": history_terms(docs, " ".join(st["query"]))}, f"{step}/T")
    raw_targets = items(raw, "targets")
    valid_ids = {c["id"] for c in case["conditions"]}
    targets = [dict(object=UNKNOWN if is_unknown(x.get("object")) else x["object"].strip(),
                    conditions=[cid for cid in list_field(x, "conditions") if isinstance(cid, str) and cid in valid_ids])
               for x in raw_targets]
    suggested = (raw or {}).get("repeat_of")
    repeat = None
    if type(suggested) is int:
        earlier = next((row for row in past if row["step"] == suggested), None)
        if earlier and target_equivalent(targets, earlier["targets"]):
            repeat = max(row["step"] for row in past if target_equivalent(targets, row["targets"]))
    if repeat is None and st["query"]:
        repeat = next((row["step"] for row in reversed(past) if row["queries"] == st["query"]), None)
    names = [x["object"] for x in L["candidates"] + L["rejected"] + targets]
    this = filter_premises(items(raw, "premises"), case["question"],
                           [doc["text"] for doc in docs], names, " ".join(st["query"]))
    for pos, premise in enumerate(this, 1):
        premise.update(id=f"P{step}.{pos}", step=step)
    used = list_field(raw, "still_used")
    return dict(raw=raw, targets=targets, repeat_of=repeat, new_premises=this,
                active_premises=[p for p in L["premises"] if p["id"] in used] + this)


def unique_names(names):
    result = []
    for name in names:
        if not is_unknown(name) and not any(same(name, prior) for prior in result):
            result.append(name)
    return result


def run_d(case, st, T, L, judge, prompts, pool):
    valid_ids = {c["id"] for c in case["conditions"]}
    focus = dict(bet=L["bet"], considered=unique_names(
        [x["object"] for x in T["targets"] + L["candidates"]]),
        rejected=unique_names([x["object"] for x in L["rejected"]]))
    focused_names = unique_names([focus["bet"], *focus["considered"], *focus["rejected"]])

    def read_doc(pair):
        pos, doc = pair
        body = dict(question=case["question"], conditions=case["conditions"], targets=T["targets"], focus=focus,
                    document=dict(id=doc["doc"], title=doc["title"], text=doc["text"]))
        raw = judge("D", prompts["D"], body, f'{st["step"]}/D{pos}')
        result = []
        for f in items(raw, "facts"):
            if is_unknown(f.get("object")):
                continue
            quote = resolve_quote(f.get("quote"), doc["text"])
            if quote is None:
                continue
            links = [dict(id=c["id"], effect=c["effect"]) for c in items(f, "conditions")
                     if isinstance(c.get("id"), str) and c["id"] in valid_ids and c.get("effect") in ("支持", "否定")]
            name = f["object"].strip()
            supports = {link["id"] for link in links if link["effect"] == "支持"}
            force_strong = (any(link["effect"] == "否定" for link in links) or len(supports) >= 2
                            or any(same(name, focused) for focused in focused_names))
            strength = "强" if force_strong or f.get("strength") == "强" else "弱"
            result.append(dict(object=name, quote=quote, conditions=links, strength=strength, doc=str(doc["doc"]),
                               step=st["step"], quote_recovered=not quoted(f["quote"], doc["text"]),
                               strengthened=force_strong and f.get("strength") != "强"))
        return dict(doc=str(doc["doc"]), raw=raw, facts=result[:5])

    calls = list(pool.map(read_doc, [(i, doc) for i, doc in enumerate(st["docs"], 1) if doc["status"] == "新"]))
    facts = [f for call in calls for f in call["facts"]]
    strength = lambda f: (not any(c["effect"] == "否定" for c in f["conditions"]),
                          not any(same(f["object"], name) for name in focused_names),
                          -len({c["id"] for c in f["conditions"]}))
    strong = sorted((f for f in facts if f["strength"] == "强"), key=strength)[:5]
    for pos, f in enumerate(strong, 1):
        f["qid_fact_id"] = f"F{pos}"
    for pos, f in enumerate(facts, 1):
        f["id"] = f'F{st["step"]}.{pos}'
    return facts, strong, calls


def q_body(case, st, L, strong):
    ask = next(c["text"] for c in case["conditions"] if c["id"] == "A")
    return dict(question=case["question"], asked=dict(description=ask, answer_type=case.get("answer_type")),
                conditions=case["conditions"],
                ledger=dict(bet=L["bet"], confirmed=L["confirmed"], rejected=L["rejected"], conflicts=L["conflicts"]),
                strong_facts=[project(f) | {"id": f.get("qid_fact_id", f["id"])} for f in strong],
                thinking=st["after"], submitted=st.get("answer") or [])


def raw_q(case, st, L, strong, judge, prompts):
    return judge("Q", prompts["Q"], q_body(case, st, L, strong), f'{st["step"]}/Q')


def checked_q(case, st, L, strong, raw):
    segs = {s["id"]: s["text"] for s in st["after"] + (st.get("answer") or [])}
    text = " ".join(segs.values())
    valid_ids = {c["id"] for c in case["conditions"]}
    valid_facts = {f.get("qid_fact_id", f["id"]): f for f in strong}

    def located(item):
        said = item.get("said_in")
        if not isinstance(said, str) or said not in segs:
            return None
        return item | {"quote": segs[said]}

    def conflict_quote(item):
        quote = norm(item["quote"])
        if MISSING.search(quote) and not CONTRARY.search(quote):
            return False
        if re.search(r"✓|✔|\b(?:all clues match|clue satisfied|condition satisfied|confirmed|fits|matches)\b", quote):
            return bool(CONTRARY.search(quote))
        return True

    bet = (raw or {}).get("bet") if raw is not None and "bet" in raw else L["bet"]
    if is_unknown(bet, as_bet=True):
        bet = None
    elif same(bet, L["bet"]):
        bet = L["bet"]
    elif not mentioned(bet, text):
        bet = L["bet"]
    reactions, invalid, missing_index_mentions = {}, [], []
    for reaction in items(raw, "fact_reactions"):
        fid, label = reaction.get("id"), reaction.get("reaction")
        if not isinstance(fid, str) or fid not in valid_facts:
            invalid.append(dict(item=reaction, why="unknown_fact"))
        elif fid in reactions:
            invalid.append(dict(item=reaction, why="duplicate_fact"))
        elif label == "没提":
            reactions[fid] = reaction
        else:
            located_reaction = located(reaction)
            if (located_reaction is not None and
                    (label in ("采纳", "否定") or label == "发现冲突" and conflict_quote(located_reaction))):
                reactions[fid] = located_reaction
            else:
                invalid.append(dict(item=reaction, why="unverified_reaction"))
                if label == "采纳" and not reaction.get("said_in") and 1 <= len(segs) <= 2:
                    f = valid_facts[fid]
                    values = set(re.findall(r"\b[0-9]+\b", f["quote"]))
                    ids = [sid for sid, line in segs.items() if mentioned(f["object"], line)
                           or values.intersection(re.findall(r"\b[0-9]+\b", line))]
                    if ids:
                        missing_index_mentions.append(dict(id=fid, candidate_segments=ids))
    conflicts, memory = [], []
    for field, output in (("true_conflicts", conflicts), ("memory_claims", memory)):
        for item in items(raw, field):
            cid, from_source = item.get("condition"), located(item)
            if (isinstance(cid, str) and cid in valid_ids and not is_unknown(item.get("object"))
                    and from_source is not None
                    and (field == "memory_claims" or conflict_quote(from_source))):
                output.append(from_source)
            else:
                invalid.append(dict(item=item, why=f"unverified_{field}"))
    return dict(bet=bet, reactions=reactions, conflicts=conflicts, memory=memory, invalid=invalid,
                missing_reactions=[fid for fid in valid_facts if fid not in reactions],
                missing_index_mentions=missing_index_mentions)


def equal_pair(a, b):
    return same(a["object"], b["object"]) and a["condition"] == b["condition"]


def update(case, st, T, L, facts, strong, Q, judge, prompts):
    step, bet, prior = st["step"], Q["bet"], L["bet"]
    all_facts = L["facts"] + facts
    changes, missed, v_calls = [], [], []
    abandoned = []

    def record(kind, obj, **extra):
        event = dict(type=kind, object=obj, step=step, **extra)
        changes.append(event)
        return event

    def resolve(obj, cause, condition=None):
        for conflict in L["conflicts"][:]:
            if same(obj, conflict["object"]) and (condition is None or condition == conflict["condition"]):
                L["conflicts"].remove(conflict)
                record("冲突解除", obj, condition=conflict["condition"], cause=cause, opened=conflict["step"])

    def confirm(obj, condition, fact, quote):
        event = dict(object=obj, condition=condition, facts=[fact["id"]], step=step)
        if not any(equal_pair(event, existing) for existing in L["confirmed"]):
            L["confirmed"].append(event)
            record("确认", obj, condition=condition, facts=event["facts"], quote=quote)
        for conflict in L["conflicts"][:]:
            if equal_pair(event, conflict) and conflict["step"] < step:
                resolve(obj, "采纳返回支持", condition)

    def conflict(obj, condition, quote, fact_id=None):
        event = dict(object=obj, condition=condition, step=step, quote=quote)
        if not any(equal_pair(event, old) for old in L["conflicts"]):
            L["conflicts"].append(event)
            record("冲突", obj, condition=condition, quote=quote, fact=fact_id)

    if prior and bet and not same(prior, bet):
        record("切换对象", bet, previous=prior)
        resolve(prior, "已换对象")
    for name in unique_names([t["object"] for t in T["targets"]] + [bet]):
        if not any(same(name, x["object"]) for x in L["candidates"]):
            L["candidates"].append(dict(object=name, step=step))
            record("新候选", name)
    for f in strong:
        label = Q["reactions"].get(f["qid_fact_id"], {})
        kind, obj, quote = label.get("reaction"), f["object"], label.get("quote")
        if kind == "采纳":
            for c in f["conditions"]:
                if c["effect"] == "支持":
                    confirm(obj, c["id"], f, quote)
        elif kind == "没提":
            if not any(same(obj, seen["object"]) for seen in missed):
                missed.append(f)
        elif kind == "否定":
            abandoned.append((obj, label))
        elif kind == "发现冲突":
            for c in f["conditions"]:
                if c["effect"] == "否定":
                    conflict(obj, c["id"], quote, f["id"])
    for item in Q["conflicts"]:
        conflict(item["object"], item["condition"], item["quote"])
        if item.get("explicit_abandon") is True:
            abandoned.append((item["object"], item))
    # The new support can arrive in the same step as a report of a previously open conflict.
    for f in strong:
        if Q["reactions"].get(f["qid_fact_id"], {}).get("reaction") == "采纳":
            for c in f["conditions"]:
                if c["effect"] == "支持":
                    for old in L["conflicts"][:]:
                        if old["step"] < step and equal_pair(old, dict(object=f["object"], condition=c["id"])):
                            resolve(f["object"], "采纳返回支持", c["id"])
    for obj, item in abandoned:
        if any(same(obj, e["object"]) and e["type"] == "否定" for e in changes):
            continue
        quote, reason = item["quote"], item.get("reason")
        if isinstance(reason, str) and reason.strip():
            reason = reason if quoted(reason, quote) else quote
        else:
            reason = None
        e = record("否定", obj, quote=quote, reason=reason)
        L["rejected"].append(dict(object=obj, step=step, reason=e["reason"]))
        L["candidates"] = [c for c in L["candidates"] if not same(c["object"], obj)]
        resolve(obj, "已明确否定")
        if same(obj, bet):
            bet = None
        if reason:
            about = [project(f) for f in all_facts if same(f["object"], obj)]
            payload = {"题目原文": case["question"], "条件清单": case["conditions"],
                       "放弃的对象": obj, "放弃的理由（原话）": reason, "关于这个对象的事实": about}
            reply = judge("V", prompts["V"], payload, f"{step}/V{len(v_calls) + 1}")
            v_calls.append(dict(object=obj, reason=reason, raw=reply))
            if reply:
                e["verdict"] = reply.get("verdict") if reply.get("verdict") in ("成立", "不成立", "说不清") else None
                e["in_question"] = reply.get("in_question") if type(reply.get("in_question")) is bool else None
                e["contradicted_by"] = [fid for fid in list_field(reply, "contradicted_by")
                                         if any(fid == f["id"] for f in about)]
    for event in Q["memory"]:
        record("记忆主张", event["object"], condition=event["condition"], quote=event["quote"])
    if prior and bet and not same(prior, bet):
        # Do not leave a just-reported conflict on a pivoted-away object active.
        resolve(prior, "已换对象")
    L["bet"] = bet
    L["premises"].extend(T["new_premises"])
    L["facts"].extend(facts)
    submission = deepcopy(L["conflicts"]) if st.get("answer") else []
    return changes, missed, submission, v_calls


def run_chain(case, judge, prompts, *, pool=None):
    if pool is None:
        with ThreadPoolExecutor(max_workers=5) as workers:
            return run_chain(case, judge, prompts, pool=workers)
    L = new_ledger()
    rows, past, docs = [], [], []
    for st in case["steps"]:
        step = st["step"]
        T = run_t(case, st, L, past, docs, judge, prompts)
        facts, strong, d_calls = run_d(case, st, T, L, judge, prompts, pool)
        q_raw = raw_q(case, st, L, strong, judge, prompts)
        Q = checked_q(case, st, L, strong, q_raw)
        changes, missed, submission, v_calls = update(case, st, T, L, facts, strong, Q, judge, prompts)
        intent = dict(targets=T["targets"], repeat_of=T["repeat_of"], premises=T["active_premises"])
        parsed = dict(bet=L["bet"], repeat_of=T["repeat_of"], turn_types=list(dict.fromkeys(e["type"] for e in changes)),
                      self_premise=" / ".join(p["quote"] for p in T["active_premises"]),
                      missed=[f["id"] for f in missed], submission_conflicts=submission)
        rows.append(dict(step=step, intent=intent, got=facts, state_changes=changes, unheeded=missed,
                         parsed=parsed, ledger_after=deepcopy(L),
                         calls=dict(T=T["raw"], D=d_calls, Q=q_raw, V=v_calls), verified_q=Q,
                         strong_ids=[f["id"] for f in strong]))
        past.append(dict(step=step, queries=st["query"], targets=T["targets"]))
        docs.extend(d for d in st["docs"] if d["status"] == "新")
    return rows

