"""Dataset-independent T/D/Q/V ledger over normalized trajectory rows."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import re
import unicodedata

UNKNOWN = "未知"
STOP = set("the an a and or of for to from with at on in by which what who where when is was were be are it its their this that".split())
GENERIC = set("author writer inventor artisan candidate person man woman wife husband spouse someone city place country year date company organization organisation institution book title document source result object individual subject item event product device actor actress researcher".split())
GENERIC |= {"作者", "候选人", "某人", "妻子", "丈夫", "城市", "地点", "机构", "文档", "对象", "年份"}
GENERIC.update("section part chapter subsection paragraph blog post article page list winner award category entry index contents heading excerpt".split())
GENERIC_NUMBER = re.compile(r"(?:\d+[a-z]?|[a-z]\d*|[ivxlcdm]{2,6})")
DASHES = str.maketrans({chr(i): "-" for i in (0x058A, 0x05BE, 0x1400, 0x1806, *range(0x2010, 0x2016),
                                            0x2053, 0x207B, 0x208B, 0x2212, 0x2E17, 0x2E1A, 0x2E3A,
                                            0x2E3B, 0x2E40, 0x2E5D, 0x301C, 0x3030, 0x30A0,
                                            0xFE31, 0xFE32, 0xFE58, 0xFE63, 0xFF0D, 0x10EAD)})
DOC_ID = re.compile(r"(?:[\w.-]+:[0-9][\w.-]*|doc(?:ument)?\s*(?:id\s*)?[:# ]\s*\S+|\[?\d+\]?)", re.I)
DATE = re.compile(r"(?:\d{1,4}[-/.]\d{1,2}(?:[-/.]\d{1,4})?|\d{4}年代?|\d+(?:年|月|日)|\d{3,4}s)")
MISSING = re.compile(r"\b(?:still need to|need to (?:check|find|verify|confirm|search)|not (?:yet )?(?:found|confirmed)|"
                     r"no (?:mention|information|evidence)|(?:cannot|could not|did not) find|"
                     r"(?:can't|couldn't|didn't|haven't) find|unclear|unverified)\b|尚未|还要核实|未找到")
MISSING_EXT = re.compile(
    r"(?:" + MISSING.pattern + r")|"
    r"\b(?:(?:do(?:es)?n't|do(?:es)? not|didn't|did not|not)\s+"
    r"(?:explicitly\s+|clearly\s+|directly\s+)?(?:mention|state|specify|indicate|show|confirm|say|provide|include)|"
    r"not\s+(?:explicitly\s+|clearly\s+)?(?:mentioned|stated|specified|indicated|shown|provided|given|clear)|"
    r"no\s+(?:explicit\s+|clear\s+|direct\s+)?(?:mention|details?|indication|confirmation|record|info))\b|"
    r"未提及|没提到|没有提到|未说明|没有说明|未明确",re.I)
POSITIVE = re.compile(r"✓|✔|\b(?:all clues match|clue satisfied|condition satisfied|confirmed|fits|matches)\b|符合|已满足")
NEGATIVE = re.compile(r"\b(?:contradict\w*|conflict\w*|mismatch\w*|inconsistent|instead of|"
                      r"(?:do(?:es)?n't|do(?:es)? not|didn't|did not) (?:match|fit|meet)|never)\b|不符|冲突|矛盾")
META = re.compile(r"^\s*[^\W\d][^\n:：]{0,30}[:：][ \t]", re.UNICODE)
SENTENCE_BREAK = re.compile(r'[.!?]+[”’"\')\]]*(?=\s|$)|[。！？]+[”’"\')\]]*')

ABBREVIATION_END = re.compile(
    r"(?<!\w)(?:[A-Z]|(?:[A-Za-z]{1,2}\.)+[A-Za-z]{1,2}|"
    r"(?i:dr|mr|mrs|ms|prof|st|jr|sr|vs|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec|"
    r"approx|etc|no|inc|ltd|co))\.$"
)
DOC_META = re.compile(r"^\s*(title|date|author)\s*[:：]\s*(.*?)\s*$", re.I)
D_EFFECTS = ("支持", "否定", "线索")
D_GENERIC = GENERIC | {"dish","creator","thesis","dishes","creators","theses"}
NEXT_MOVES = ("follow_lead","switch_condition","rephrase_retry","verify_locked","open_doc","submit_answer","stop_no_answer")
ANONYMOUS_AUTHOR = {
    "author", "the author", "writer", "the writer", "blogger", "the blogger",
    "anonymous author", "unnamed author", "article author", "blog author",
    "作者", "匿名作者", "博主",
}
OPEN_TEXT = re.compile(r"^\s*(open|read|page|scroll)\s+(.+?)\s*$", re.I)
OFFSET = re.compile(r"^(.+?)\s+(?:offset|page)\s*[:=]?\s*([+-]?\d+)$", re.I)
PROPER = re.compile(r"\b[A-Z][\w’'-]*(?:\s+(?:[A-Z][\w’'-]*|of|and|de|van)){1,5}\b")
REF = re.compile(r"\b(?:doc(?:ument)?\s*(?:id\s*)?[:# ]\s*([0-9][\w.-]*)|([\w.-]+:[0-9][\w.-]*))", re.I)
LOCATOR = re.compile(r"(?:N|ANS)[1-9]\d*")


TOOL_TAG = re.compile(r"<(/?)(tool_call|function|parameter)(?:=[^>]*|[ \t]+[^>]*)?[ \t]*>", re.I)
PAREN = re.compile(r"\(([^()]*)\)")


def norm(text):
    if not isinstance(text, str):
        return ""
    return " ".join(unicodedata.normalize("NFKC", text).translate(DASHES).casefold().replace("’", "'").split())


def words(text):
    return re.findall(r"[^\W_]+", norm(text))


def key(text):
    return " ".join(words(text))


def name_variants(text):
    normalized = norm(text)
    names = [normalized, PAREN.sub(" ", normalized), *PAREN.findall(normalized)]
    return [tokens for name in names if (tokens := words(name))]


def same(a, b):
    return any(x == y or (len(x) >= 2 and len(y) >= 2 and x[0] == y[0] and x[-1] == y[-1])
               for x in name_variants(a) for y in name_variants(b))


def usable(name):
    n = norm(name).strip(" \"'")
    core = set(words(n)) - STOP
    if not core or (core & GENERIC and all(w in GENERIC or GENERIC_NUMBER.fullmatch(w) for w in core)):
        return False
    return not (n.startswith(("未知", "不明", "unknown", "unnamed", "unidentified", "docid"))
                or n in {"none", "null", "unresolved", "n/a"}
                or DOC_ID.fullmatch(n) or DATE.fullmatch(n))


def phrase_in(name, source):
    k = key(name)
    return bool(k) and f" {k} " in f" {key(source)} "


def literal_phrase_in(term, text):
    return bool(term) and re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", norm(text)) is not None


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
            if m.group().startswith(".") and not m.group().startswith("..") and (
                    ABBREVIATION_END.search(line,0,m.start()+1)):
                continue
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


def clean_after(original, previous):
    prefix = 0
    for current, prior in zip(original, previous):
        if current["text"] != prior["text"]:
            break
        prefix += 1
    kept, stack = [], []
    audit = dict(prefix_removed=prefix, tool_segments_removed=0, tool_segments_trimmed=0)
    for index, segment in enumerate(original):
        text = segment["text"]
        chunks, offset = [], 0
        for mark in TOOL_TAG.finditer(text):
            if not stack:
                chunks.append(text[offset:mark.start()])
            closing, tag = mark.groups()
            tag = tag.casefold()
            if closing:
                if tag in stack:
                    last = len(stack)-1-stack[::-1].index(tag)
                    del stack[last:]
            else:
                stack.append(tag)
            offset = mark.end()
        if not stack:
            chunks.append(text[offset:])
        if index < prefix:
            continue
        visible = "".join(chunks)
        if visible == text:
            kept.append(segment)
        elif visible.strip():
            kept.append(segment | {"text":visible})
            audit["tool_segments_trimmed"] += 1
        else:
            audit["tool_segments_removed"] += 1
    return kept,audit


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


def overlapping_targets(left, right):
    if not left or {key(t["object"]) for t in left} != {key(t["object"]) for t in right}:
        return False
    a = {c for t in left for c in t["conditions"]}
    b = {c for t in right for c in t["conditions"]}
    return bool(a & b) or (not a and not b)


def role_request(case):
    return {"conditions":[{"id":c["id"],"text":c["text"]} for c in case["conditions"]]}


def augment_roles(case, raw):
    def valid(role):
        return isinstance(role,str) and re.fullmatch(r"[a-z][a-z0-9_]{0,47}",role) is not None

    raw = raw if isinstance(raw, dict) else {}
    base = role_request(case)["conditions"]
    answer = raw.get("answer_role")
    roles = raw.get("condition_roles")
    roles = roles if isinstance(roles, dict) else {}
    complete_roles = set(roles)=={c["id"] for c in base} and all(map(valid,roles.values()))
    aligned = complete_roles and "A" in roles and answer != roles["A"]
    if aligned:
        answer = roles["A"]
    valid_roles = valid(answer) and complete_roles
    valid_roles = valid_roles and ("A" not in roles or answer == roles["A"])
    if not valid_roles:
        answer = "target_entity"
        roles = {c["id"]:answer for c in base}
    linked = raw.get("linked_roles")
    linked = unique(r for r in linked if valid(r) and r!=answer and r in roles.values()) if valid_roles and isinstance(linked,list) else []
    return case | dict(conditions=[c|{"role":roles[c["id"]]} for c in base], answer_role=answer,
                       linked_roles=linked, role_fallback=not valid_roles, r0_answer_role_aligned=aligned)


def run_t(case, step, history, judge, prompt, *, seen_entities=()):
    queries, opens = query_actions(step)
    number = step["step"]
    action = "mixed" if queries and opens else "open" if opens else "search" if queries else "other"
    output = dict(action=action, queries=queries, opens=opens, targets=[], repeat_of=None, self_constraints=[],
                  audit=dict(outside_query_objects=0, filtered_objects=0, self_constraints_filtered=0))
    raw = None
    if opens and not queries:
        output["targets"] = [dict(object=o["doc"], conditions=[]) for o in opens]
        if all(norm(o["doc"]) not in {"", "none", "null", "unknown"} for o in opens):
            output["repeat_of"] = next((r["step"] for r in reversed(history)
                                        if r["action"] == "open" and open_signature(r["opens"]) == open_signature(opens)), None)
    if not queries:
        return output, raw

    raw = judge("T", prompt, dict(conditions=role_request(case)["conditions"], queries=queries,
                                 prior=[{k: r[k] for k in ("step", "queries", "targets")} for r in history
                                        if r["action"] in {"search", "mixed"}]), f"{number}/T")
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
    supplied = [case["question"], *(c["text"] for c in case["conditions"])]
    known = [*seen_entities, *(t["object"] for t in output["targets"])]
    for constraint in records(raw, "self_constraints"):
        term = norm(constraint.get("term"))
        kind = constraint.get("kind")
        if (not term or not words(term) or not isinstance(kind, str) or not kind.strip()
                or not any(literal_phrase_in(term, query) for query in queries)
                or any(literal_phrase_in(term, text) for text in supplied)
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


def parse_doc_meta(text):
    """Read the front-matter block, or inspect the first ten lines."""
    lines = text.lstrip("\ufeff \t\r\n").splitlines()
    metadata = dict.fromkeys(("title","date","author"))
    if lines and lines[0].strip() == "---":
        closing = next((i for i,line in enumerate(lines[1:],1) if line.strip() in {"---","..."}),None)
        candidates = lines[1:closing] if closing is not None else lines[1:10]
    else:
        candidates = lines[:10]
    for line in candidates:
        match = DOC_META.fullmatch(line)
        if match:
            key_name, value = match.groups()
            key_name = key_name.casefold()
            if len(value) >= 2 and value[0] in ("'", '"') and value[0] == value[-1]:
                value = value[1:-1].strip()
            if metadata[key_name] is None and value:
                metadata[key_name] = value
    return metadata


DOCUMENT_WORDS = frozenset("section part chapter subsection blog post article page list entry heading excerpt document".split())


def document_generic(obj):
    tokens = words(obj)
    return bool(DOCUMENT_WORDS.intersection(tokens)) and all(
        w in D_GENERIC or w in STOP or GENERIC_NUMBER.fullmatch(w) for w in tokens
    )


def clean_document(text, docid):
    meta = parse_doc_meta(text)
    author = meta["author"]
    known_author = usable(author) and key(author) not in ANONYMOUS_AUTHOR and not document_generic(author)
    title = meta["title"]
    known_title = usable(title) and key(title) not in D_GENERIC and not document_generic(title)
    header = meta | dict(default_object=author if known_author else title if known_title else f"doc:{docid}")
    sentences = document_sentences(text)
    shown = []
    for sentence in sentences:
        fragment = sentence["text"].strip()
        if not fragment or fragment in {"---","..."}:
            continue
        match = DOC_META.fullmatch(fragment)
        if match and norm(match[2].strip(chr(34)+chr(39)))==norm(meta[match[1].lower()]):
            continue
        shown.append(sentence)
    return header, shown, len(sentences), known_author


def collect_d(case, step, judge, prompt, pool):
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
                     cross_role_negation_blocked=0,d_input_removed=original_count-len(sentences))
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
            if key(obj) in ANONYMOUS_AUTHOR or (not known_author and document_generic(obj)):
                obj = header["author"] if known_author else header["default_object"]
                audit["anonymous_title_fallback"] += 1
            if obj != header["default_object"] and (not usable(obj) or key(obj) in D_GENERIC or document_generic(obj)):
                audit["invalid_object"] += 1
                continue
            ordered = sorted(set(ids), key=lambda i: int(i[1:]))
            if len(ordered) > 6:
                audit["d_sent_truncated"] += 1
                ordered = ordered[:6]
            spans = [by_id[i] for i in ordered]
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
                if len(roles)>1 and role is not None and role!=valid[cid] and effect=="否定":
                    audit["cross_role_negation_blocked"] += 1
                    continue
                link = {"id":cid,"effect":effect}
                if link not in links:
                    links.append(link)
            quote = ("".join(spans) if all(int(b[1:]) == int(a[1:])+1 for a,b in zip(ordered,ordered[1:]))
                     else "\n".join(spans))
            if (qw := set(words(quote))) and qw <= set(words(obj)):
                audit["bare_name_filtered"] += 1
                continue
            kept.append(dict(id=f'{step["step"]}.{pos}.{rank}', doc=docid, object=obj.strip(),
                             source_step=step["step"], sent_ids=ordered, spans=spans,
                             quote=quote, conditions=links, role=role, document_index=pos,
                             doc_meta={k:header[k] for k in ("title","date")}))
        return dict(doc=docid,doc_meta=header,raw=raw,facts=kept,audit=audit,sentence_count=len(sentences))

    pairs = [(i, d) for i, d in enumerate(step["docs"], 1) if new_document(d)]
    calls = list(pool.map(one, pairs))
    return [f for c in calls for f in c["facts"]], calls


def known_entity(fact, inventory):
    return any(same(fact["object"], name) for name in inventory)


def explicitly_read(doc, text, refs):
    if doc_mentioned(doc, refs):
        return True
    escaped = re.escape(norm(doc))
    if doc.isdecimal():
        pattern = rf"\[\s*{escaped}\s*\]|\bdoc(?:ument)?\s*(?:id\s*)?[:#=]?\s*{escaped}(?![\w.-])"
    else:
        pattern = rf"(?<![\w.-]){escaped}(?![\w.-])"
    return bool(re.search(pattern, norm(text)))


def old_fact_eligible(fact, L, text, refs):
    supports = [c["id"] for c in fact["conditions"] if c["effect"] == "支持"]
    if supports and all(has_pair(L["confirmed"], fact["object"], cid) for cid in supports):
        return False
    if not supports and not any(c["effect"] == "否定" for c in fact["conditions"]):
        return False
    return explicitly_read(fact["doc"], text, refs) or (
        fact["id"] in L["unheeded_fact_ids"] and phrase_in(fact["object"], text))


def non_answer_support(links):
    return {c["id"] for c in links if c["id"] != "A" and c["effect"] == "支持"}


def choose_facts(step, intent, L, current, mentions, *, name_matcher=None):
    current_text, current_names, current_refs = mentions
    after_text, _, after_refs = term_mentions(step.get("after", []))
    old_docs = {str(d["doc"]) for d in step["docs"] if not new_document(d)}
    old_pool = [f for f in L["facts"] if f["doc"] in old_docs]
    focus = [L["bet"], *L["rejected"], *(t["object"] for t in intent["targets"] if usable(t["object"]))]
    candidates = []
    counters = dict(bystander_seen=0, bystander_denied=0, bystander_insufficient=0, object_cap=0, total_cap=0,
                    old_ineligible=0, old_cap=0, per_doc_cap=0)
    bystander_denied = []
    mentioned = {f["id"] for f in current if phrase_in(f["object"], current_text)
                 or explicitly_read(f["doc"], current_text, current_refs)}
    if name_matcher is not None:
        alias_matches={f["id"] for f in current if f["id"] not in mentioned and
                       any(name_matcher(f["object"],name) for name in current_names)}
        counters["choose_facts_name_match"]=len(alias_matches)
        mentioned.update(alias_matches)
    support_needed = 2 if mentioned else 1
    counters["single_support_fill"] = 0
    for f in current + old_pool:
        old = f["source_step"] != step["step"]
        if old:
            if old_fact_eligible(f, L, after_text, after_refs):
                candidates.append((2, f, True, False))
            else:
                counters["old_ineligible"] += 1
            continue
        if f["id"] in mentioned:
            candidates.append((1, f, False, False))
        elif known_entity(f, focus):
            candidates.append((2, f, False, False))
        else:
            neighbors = [g for g in current + old_pool if same(f["object"], g["object"])]
            links = [c for g in neighbors for c in g["conditions"]]
            support = non_answer_support(links)
            counters["bystander_seen"] += 1
            if any(c["effect"] == "否定" for c in links):
                if not known_entity(f, bystander_denied):
                    counters["bystander_denied"] += 1
                    bystander_denied.append(f["object"])
            elif len(support) < support_needed or not non_answer_support(f["conditions"]):
                counters["bystander_insufficient"] += 1
            else:
                candidates.append((3, f, False, len(support) == 1))
    selected = []
    seen = set()
    old_selected = 0
    supported_by_doc = {}
    for f in current:
        entities = supported_by_doc.setdefault(f["doc"],[])
        if any(c["effect"]=="支持" for c in f["conditions"]) and not known_entity(f,entities):
            entities.append(f["object"])
    selected_by_doc = {}
    for priority, f, old, fill in sorted(candidates, key=lambda x: (x[0],
        not any(c["effect"] in ("支持","否定") for c in x[1]["conditions"]),
        -len({c["id"] for c in x[1]["conditions"]}), -x[1]["source_step"], x[1]["document_index"])):
        if fill and counters["single_support_fill"] == 2:
            continue
        signature = (f["doc"], key(f["object"]), norm(f["quote"]))
        if signature in seen:
            continue
        object_limit = 2 if priority == 3 else 3
        if sum(same(f["object"], s["object"]) for s in selected) >= object_limit:
            counters["object_cap"] += 1
            continue
        if len(selected) >= 8:
            counters["total_cap"] += 1
            continue
        if old and old_selected == 2:
            counters["old_cap"] += 1
            continue
        if not old:
            doc = f["doc"]
            if len(supported_by_doc[doc])<=1 and selected_by_doc.get(doc,0)>=3:
                counters["per_doc_cap"] += 1
                continue
            selected_by_doc[doc] = selected_by_doc.get(doc,0)+1
        old_selected += old
        counters["single_support_fill"] += fill
        seen.add(signature)
        source = f'第 {f["source_step"]} 步旧文档' if old else "本步新文档"
        selected.append(f | dict(eid=f"E{len(selected)+1}", source=source, old=old, priority=priority,
                                 single_support_fill=fill))
    return selected, counters


def snapshot(L):
    return {k: deepcopy(L[k]) for k in ("bet", "confirmed", "rejected", "conflicts", "leads", "linked")}


def evidence_quote(f, *, show_title=False):
    text = f["quote"]
    meta = f["doc_meta"]
    fields = ("title","date") if show_title else ("date",)
    suffix = [f"[doc_{k}: {meta[k]}]" for k in fields if meta[k] and norm(meta[k]) not in norm(text)]
    return text + " " + " ".join(suffix) if suffix else text


def flat_evidence(f, *, include_meta=False):
    result = {k: f[k] for k in ("doc", "object", "quote", "conditions", "source_step")}
    if include_meta:
        result["quote"] = evidence_quote(f)
        result["role"] = f["role"]
    return result


def conflict_line(text,*,extended=False):
    text = norm(text)
    missing=MISSING_EXT if extended else MISSING
    return not ((missing.search(text) or POSITIVE.search(text)) and not NEGATIVE.search(text))


def check_q(case, step, raw, evidence):
    segments = {s["id"]: s["text"] for s in named_segments(step)}
    fact_ids = {f["eid"] for f in evidence}
    cond_ids = {c["id"] for c in case["conditions"]}
    audit = dict(locator_attempted=0, locator_valid=0, locator_wrong_namespace=0, locator_unknown=0,
                 invalid_reaction=0, filtered_conflict=0, not_mentioned_said_in_cleared=0)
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
        if "check" in r:
            r = {k:v for k,v in r.items() if k != "check"}
        eid, label = r.get("id"), r.get("reaction")
        if not isinstance(eid, str) or eid not in fact_ids or eid in result["reactions"]:
            audit["invalid_reaction"] += 1
            continue
        if label == "没提":
            audit["not_mentioned_said_in_cleared"] += r.get("said_in") is not None
            result["reactions"][eid] = r | {"said_in": None}
        elif label in ("采纳", "否定"):
            located = locate(r)
            if located:
                result["reactions"][eid] = located
        else:
            audit["invalid_reaction"] += 1
    for field, dest in (("memory_fills", "memory"), ("new_true_conflicts", "conflicts")):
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


def update(case, step, intent, L, facts, evidence, raw, q, judge, prompt, *, empty_step=False):
    num, prior = step["step"], L["bet"]
    events, missed, calls = [], [], []
    sections = named_segments(step)
    segment_positions = {s["id"]: i for i, s in enumerate(sections)}
    transcript = " ".join(s["text"] for s in sections)
    bet = (raw or {}).get("bet", prior)
    if not usable(bet):
        bet = prior if intent["action"] == "open" and "bet" not in (raw or {}) else None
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
            if item.get("source") == "hard_denial":
                e.update(source="hard_denial", fact=item["fact"], doc=item["doc"], sent_ids=item["sent_ids"])
            L["conflicts"].append(e.copy())

    docs = L["facts"] + facts
    role_by_condition = {c["id"]:c.get("role") for c in case["conditions"]}
    targeted = [t["object"] for t in intent["targets"]] if intent["action"] in {"search","mixed"} else []
    for obj in targeted + [bet]:
        if not usable(obj) or any(same(obj, x) for x in L["rejected"]):
            continue
        existing = next((i for i,x in enumerate(L["candidates"]) if same(obj,x)),None)
        if existing is None:
            L["candidates"].append(obj)
            event("新候选", obj)
        elif PAREN.search(norm(obj)) and not PAREN.search(norm(L["candidates"][existing])):
            L["candidates"][existing] = obj
    rejections = [(f["object"], q["reactions"][f["eid"]]) for f in evidence
                  if q["reactions"].get(f["eid"], {}).get("reaction") == "否定"]
    rejections += [(item["object"], item) for item in q["conflicts"] if item.get("explicit_abandon") is True]
    seen_rejections, excluded = [], []
    q["audit"]["repeated_rejections_suppressed"] = 0
    for obj, item in rejections:
        if any(same(obj, x) for x in L["rejected"]):
            q["audit"]["repeated_rejections_suppressed"] += 1
            if same(bet,obj):
                bet = None
            continue
        if any(same(obj, x) for x in seen_rejections):
            continue
        seen_rejections.append(obj)
        pos = segment_positions[item["said_in"]]
        context = sections[max(0, pos-1):pos+3]
        raw_v = judge("V", prompt, dict(conditions=role_request(case)["conditions"], object=obj, reason=item.get("reason"),
                    context=context, facts=[flat_evidence(f) for f in docs if same(f["object"], obj)]),
                    f"{num}/V{len(calls)+1}")
        actual = (raw_v or {}).get("actually_rejected")
        actual = actual if type(actual) is bool else None
        verdict = (raw_v or {}).get("verdict")
        verdict = verdict if actual is True and verdict in ("成立", "不成立", "说不清") else None
        in_question = (raw_v or {}).get("in_question")
        in_question = in_question if type(in_question) is bool else None
        premise = actual is True and in_question is False
        calls.append(dict(object=obj, said_in=item["said_in"], context=context, raw=raw_v, verdict=verdict,
                          actually_rejected=actual, rolled_back=actual is False, in_question=in_question,
                          out_of_question_premise=premise))
        if actual is not True:
            if bet is None and same(prior, obj):
                bet = prior
            continue
        excluded.append(obj)
        event("否定", obj, quote=item["quote"], said_in=item["said_in"], reason=item.get("reason"),
              verdict=verdict, in_question=in_question, out_of_question_premise=premise)
        if not any(same(obj, name) for name in L["rejected"]):
            L["rejected"].append(obj)
        L["candidates"] = [x for x in L["candidates"] if not same(x, obj)]
        clear(obj, "明确否定")
        if same(bet, obj):
            bet = None

    if prior and bet and not same(prior, bet):
        event("切换对象", bet, previous=prior)
        clear(prior, "切换对象")

    pending = [(item["object"], item["condition"], item) for item in q["conflicts"]
               if item.get("explicit_abandon") is not True]
    for f in facts + [f for f in evidence if f["old"]]:
        if same(bet, f["object"]):
            pending.extend((f["object"], c["id"], dict(source="hard_denial", quote=f["quote"], said_in=None,
                                                       fact=f["id"], doc=f["doc"], sent_ids=f["sent_ids"]))
                           for c in f["conditions"] if c["effect"] == "否定")
    pending = [(obj, cid, item) for obj, cid, item in pending
               if not any(same(obj, rejected) for rejected in excluded) and
               not any(e["type"] == "冲突解除" and same(e["object"], obj) and e["condition"] == cid for e in events)]
    for f in evidence:
        item = q["reactions"].get(f["eid"], {})
        label, obj = item.get("reaction"), f["object"]
        if label == "采纳":
            if all(link["effect"] == "线索" for link in f["conditions"]) and not any(
                    item["fact"] == f["id"] for item in L["leads"]):
                e = event("采纳线索", obj, fact=f["id"], doc=f["doc"], source_step=f["source_step"],
                          conditions=deepcopy(f["conditions"]), said_in=item["said_in"], quote=item["quote"])
                L["leads"].append(e.copy())
            for link in f["conditions"]:
                cid = link["id"]
                if link["effect"] != "支持":
                    continue
                if not has_pair(L["confirmed"], obj, cid):
                    e = event("回头采纳" if f["old"] else "确认", obj, condition=cid, fact=f["id"],
                              source_step=f["source_step"], said_in=item["said_in"], quote=item["quote"])
                    L["confirmed"].append(e.copy())
                    role = role_by_condition[cid]
                    if role in case.get("linked_roles",()) and f["role"] in (None,role):
                        L["linked"].append(dict(object=obj,role=role,condition=cid,source_step=f["source_step"]))
                if not any(same(obj, other) and cid == cond for other, cond, _ in pending):
                    clear(obj, "采纳文档支持", cid)
    q["audit"]["background_unmentioned_suppressed"] = 0
    for f in (() if empty_step else evidence):
        if f["old"] or q["reactions"].get(f["eid"],{}).get("reaction")!="没提":
            continue
        L["unheeded_fact_ids"].add(f["id"])
        remaining = [c for c in f["conditions"] if not has_pair(L["confirmed"],f["object"],c["id"])]
        focus = any(same(f["object"],obj) for obj in (*targeted,bet))
        bystander = (not any(c["effect"]=="否定" for c in f["conditions"]) and
                     len(non_answer_support(remaining)) >= (2 if bet else 1))
        if remaining and (focus or bystander) and not known_entity(f,[m["object"] for m in missed]):
            missed.append(f)
        else:
            q["audit"]["background_unmentioned_suppressed"] += 1

    # Use document provenance when both the program and Q identify the same conflict.
    for obj, cid, item in sorted(pending, key=lambda x: x[2].get("source") != "hard_denial"):
        add_conflict(obj, cid, item)

    q["audit"]["memory_suppressed_seen"] = 0
    for item in q["memory"]:
        obj, cid = item["object"], item["condition"]
        if any(same(f["object"], obj) for f in docs):
            q["audit"]["memory_suppressed_seen"] += 1
            continue
        if has_pair(L["confirmed"], obj, cid) or has_pair(L["memory"], obj, cid):
            continue
        e = event("记忆补全", obj, condition=cid, quote=item["quote"], said_in=item["said_in"])
        L["memory"].append(e.copy())
    L["bet"] = bet
    L["facts"].extend(facts)
    return events, missed, calls


def microcot_audit(raw_t, d_calls, raw_q):
    details = {}
    scope = (raw_t or {}).get("query_scope")
    if isinstance(scope, str) and scope.strip():
        details["query_scope"] = scope
    gists = [dict(doc=call["doc"],fact=index,text=row["gist"])
             for call in d_calls for index,row in enumerate(records(call["raw"],"facts"),1)
             if isinstance(row.get("gist"),str) and row["gist"].strip()]
    checks = [dict(id=row["id"],text=row["check"]) for row in records(raw_q,"reactions")
              if isinstance(row.get("id"),str) and isinstance(row.get("check"),str) and row["check"].strip()]
    if gists:
        details["gist"] = gists
    if checks:
        details["check"] = checks
    return details


def derive_next_move(step, intent, next_intent):
    submitted = next((item for item in step.get("answer") or [] if item["id"].startswith("ANS")), None)
    after = step.get("after") or []
    locator = submitted or (after[-1] if after else None)
    if submitted:
        action = "submit_answer"
    elif next_intent is None:
        action = "stop_no_answer"
    elif next_intent["action"] == "open":
        action = "open_doc"
    elif next_intent["recheck_confirmed"]:
        action = "verify_locked"
    elif next_intent["repeat_of"] is not None:
        action = "rephrase_retry"
    else:
        current = {c for t in intent["targets"] for c in t["conditions"] if c != "A"}
        following = {c for t in next_intent["targets"] for c in t["conditions"] if c != "A"}
        action = "switch_condition" if current and following and current.isdisjoint(following) else "follow_lead"
    return dict(type=action, said_in=locator["id"] if locator else None,
                quote=locator["text"] if locator else None)


def searches_for(intent, obj):
    return bool(intent and intent["queries"] and (any(same(t["object"],obj) for t in intent["targets"])
                or any(phrase_in(obj,query) for query in intent["queries"])))


def annotate_pursuit(row, successor, question):
    state = row["ledger_after"]
    bet = state["bet"]
    intent = row["intent"]
    events = row["state_changes"]
    targeted = [t["object"] for t in intent["targets"]] if intent["queries"] else []
    for obj in state["rejected"]:
        if phrase_in(obj,question) or not (any(same(obj,name) for name in (*targeted,bet)) or
                (successor and any(phrase_in(obj,query) for query in successor["queries"]))):
            continue
        adopted = row["verified_q"]["reactions"]
        fresh = [f["id"] for f in row["evidence"] if not f["old"] and same(f["object"],obj)
                 and any(c["effect"]=="支持" for c in f["conditions"])
                 and adopted.get(f["eid"],{}).get("reaction")=="采纳"]
        event = dict(object=obj,step=row["step"])
        if fresh:
            event.update(type="新证据重开已排除",code="reopen_rejected_with_evidence",facts=fresh)
        else:
            event.update(type="无新证据重押已排除",code="revisit_rejected_no_new_evidence")
        events.append(event)
    unresolved = sorted({c["condition"] for c in state["conflicts"] if same(c["object"],bet)})
    if unresolved and searches_for(successor,bet):
        events.append(dict(type="带冲突继续押注",code="pursue_conflicted",
                           object=bet,step=row["step"],conditions=unresolved))
    row["parsed"]["turn_types"] = unique(e["type"] for e in events)


def run_chain(case, judge, prompts, *, pool=None):
    if pool is None:
        with ThreadPoolExecutor(max_workers=5) as workers:
            return run_chain(case, judge, prompts, pool=workers)
    L = dict(bet=None, confirmed=[], rejected=[], conflicts=[], leads=[], linked=[], memory=[], candidates=[], facts=[], unheeded_fact_ids=set())
    rows, history, cleaned_steps = [], [], []
    previous = []
    seen_entities = set()
    for original in case["steps"]:
        after, cleaning = clean_after(original.get("after", []), previous)
        previous = original.get("after", [])
        step = original | {"after":after}
        cleaned_steps.append(step)
        n = step["step"]
        intent, raw_t = run_t(case, step, history, judge, prompts["T"], seen_entities=seen_entities)
        rechecked = []
        for target in intent["targets"]:
            for cid in target["conditions"]:
                row = dict(object=target["object"],condition=cid)
                if has_pair(L["confirmed"],target["object"],cid) and not has_pair(rechecked,target["object"],cid):
                    rechecked.append(row)
        intent.update(recheck_confirmed=bool(rechecked),recheck_conditions=rechecked)
        segments = named_segments(step)
        mentions = term_mentions(segments)
        facts, d_calls = collect_d(case, step, judge, prompts["D"], pool)
        evidence, review = choose_facts(step, intent, L, facts, mentions)
        body = dict(current_step={name:intent[name] for name in ("action","queries","targets")},conditions=case["conditions"],
                    ledger=snapshot(L), evidence=[flat_evidence(f,include_meta=True) | dict(id=f["eid"], source=f["source"]) for f in evidence],
                    thinking=step.get("after", []), submitted=step.get("answer") or [])
        empty_step = not body["thinking"] and not body["submitted"]
        if empty_step:
            raw_q = dict(reactions=[dict(id=f["eid"],reaction="没提",said_in=None) for f in evidence],
                         new_true_conflicts=[],bet=L["bet"],memory_fills=[])
        else:
            raw_q = judge("Q",prompts["Q"],body,f"{n}/Q")
        review["q_skipped_empty_step"] = empty_step
        q = check_q(case, step, raw_q, evidence)
        changes, missed, v_calls = update(case, step, intent, L, facts, evidence, raw_q, q, judge, prompts["V"], empty_step=empty_step)
        seen_entities.update(f["object"] for f in facts)
        seen_entities.update(e["object"] for e in changes if usable(e["object"]))
        seen_entities.update(t["object"] for t in intent["targets"] if usable(t["object"]))
        review["background_unmentioned_suppressed"] = q["audit"]["background_unmentioned_suppressed"]
        review["v_rolled_back"] = sum(c["rolled_back"] for c in v_calls)
        review["v_invalid_rejection"] = sum(c["actually_rejected"] is None for c in v_calls)
        parsed = dict(bet=L["bet"], repeat_of=intent["repeat_of"],
                      turn_types=unique(c["type"] for c in changes), missed=[f["id"] for f in missed])
        rows.append(dict(step=n, intent=intent, got=facts, evidence=evidence, state_changes=changes,
                         unheeded=missed, ledger_after=snapshot(L), calls=dict(T=raw_t, D=d_calls, Q=raw_q, V=v_calls),
                         parsed=parsed, audit=review, verified_q=q, input_cleaning=cleaning))
        if drafts := microcot_audit(raw_t, d_calls, raw_q):
            rows[-1]["microcot"] = drafts
        history.append(dict(step=n, **intent))
    for index, (row, step) in enumerate(zip(rows, cleaned_steps, strict=True)):
        successor = rows[index+1]["intent"] if index+1 < len(rows) else None
        move = derive_next_move(step, row["intent"], successor)
        row["parsed"]["next_move"] = row["verified_q"]["next_move"] = move
        # Offline signal annotation may read the actual successor, never a Judge input.
        annotate_pursuit(row,successor,case["question"])
    return rows
