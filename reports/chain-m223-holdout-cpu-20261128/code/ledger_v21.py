"""Deterministic v21 ledger and two-phase mechanism extraction."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import re

import ledger_v201 as base
from m21_logic import DATE_ASK, SPECIFIC_DATE, context_for_words, scan_premise_tokens, stall_event
from ledger_v201 import (UNKNOWN, same, phrase_in, norm, key, words, usable, records, named_segments,
                        clean_after, term_mentions, derive_next_move, flat_evidence, role_request,
                        query_actions)
from extract_v21 import run_t, collect_d
from rules_v212 import (allows_citation, answer_seen, behavior_bet, continued_next, missing_cue, name_match,
                        repeat_in_window, thinking_sentences, verify_exclusion)
from rules_m22 import (document_mentions, has_valid_question_quote, matches_gold, missed_clues,
                       premise_in_question, restates_question, valid_conflict, valid_p)

YEAR = re.compile(r"(?<![A-Za-z0-9])(?:1\d{3}|20\d{2})(?![A-Za-z0-9])")
ASSUMPTION_STOP = {"the", "and", "school", "college", "university", "of", "for", "with", "from",
                   "that", "this", "award", "prize"}
DOC_BASES = {"本步文档", "以前结果"}
Q_BASES = DOC_BASES | {"记忆或猜测", "题目"}
Q_ACTIONS = {"采纳","否定","只是提到"}
G_POSITIVE = {"命中答案","关键线索"}
ACTION_RANK = {"只是提到":0, "采纳":1, "否定":2}
EVIDENCE_STOP = base.STOP | set(("also about after again before being both could does going have having into just like "
                               "made many more most much must need next only other over same says said seems some still "
                               "such than them then they thus those through very want were will would your from "
                               "shall should there these been here whose while without whether known became become "
                               "under upon once since either neither well even which where when himself herself").split())
SCOPE_KIND = re.compile(r"\b(?:countr(?:y|ies)|nation(?:ality|alities|al)?|ethnic(?:ity)?|languages?|regions?|"
                       r"geograph(?:y|ic|ical)|years?|dates?|time|decades?|temporal)\b|国家|民族|语言|地区|年份")
YEAR_NUMBER = r"(?:1\d{3}|20\d{2})"
YEAR_SPANS = re.compile(rf"\bbetween\s+({YEAR_NUMBER})\s+and\s+({YEAR_NUMBER})\b|"
                        rf"(?<!\d)({YEAR_NUMBER})\s*(?:-|\bto\b)\s*({YEAR_NUMBER})(?!\d)")
DECADES = re.compile(r"(?<!\w)([12]\d[0-9]0)'?s\b")


def entity_record(rows, obj, match=same):
    return next((r for r in rows if match(r["object"], obj)), None)


def condition_roles(case):
    return {c["id"]: c["role"] for c in case["conditions"]}


def matches_evidence(sentence, entity, fact):
    excerpt = fact["quote"]
    letters = [ch for ch in excerpt if ch.isalpha()]
    if not letters or sum(ch.isascii() for ch in letters)*10 <= len(letters)*9:
        return True
    cited = set(re.findall(r"[a-z]+|[0-9]+", norm(excerpt)))
    said = set(re.findall(r"[a-z]+|[0-9]+", norm(sentence)))
    named = set(re.findall(r"[a-z]+", norm(entity)+" "+norm(fact["object"])))
    shared = (cited & said) - named - EVIDENCE_STOP
    return any(len(w)>=(2 if w.isdigit() else 4) for w in shared)


def check_q(case, step, raw, evidence, known, *, rules=None):
    locations = {s["id"]: s["text"] for s in named_segments(step)
                 if base.LOCATOR.fullmatch(s["id"])}
    by_id = {f["eid"]:f for f in evidence}
    cids = condition_roles(case)
    audit = dict(bad_locator=0, bad_evidence_id=0, missing_demoted=0, basis_demoted=0,
                 bad_conflict=0, bad_assumption_term=0, bad_discussed=0,
                 evidence_content_filtered=0, discussed_merged=0)
    out = dict(discussed=[], assumptions=[], bet=(raw or {}).get("bet"), audit=audit)
    queries, _ = query_actions(step)
    text = " ".join([*queries, *locations.values()])
    sentences=thinking_sentences(named_segments(step)) if rules else []
    match=name_match if rules else same
    m22=bool(rules and rules.m22)
    if m22:
        audit["q_conflict_filtered"]=0
    all_names=tuple(r["entity"] for r in records(raw,"discussed")
                    if isinstance(r.get("entity"),str)) if rules and rules.revised else ()
    for field in ("discussed","assumptions"):
        for r in records(raw,field):
            ref = r.get("said_in")
            if not isinstance(ref,str) or ref not in locations:
                audit["bad_locator"] += 1
                continue
            quote = locations[ref]
            if field == "assumptions":
                terms = r.get("terms")
                if not isinstance(terms,list) or r.get("status") not in ("新加","放弃"):
                    continue
                clean = [t.strip() for t in terms if isinstance(t,str) and t.strip() and
                         (r["status"]=="放弃" or base.literal_phrase_in(norm(t),text))]
                audit["bad_assumption_term"] += len(terms)-len(clean)
                if clean:
                    title=r.get("text")
                    out[field].append(dict(text=title if isinstance(title,str) and title.strip() else " ".join(clean),
                                           terms=clean,said_in=ref,
                                           status=r["status"],quote=quote))
                    if m22:
                        out[field][-1].update(kind=r.get("kind"),question_quote=r.get("question_quote"))
                continue
            entity, action, basis = r.get("entity"),r.get("action"),r.get("basis")
            if not usable(entity) or not isinstance(action,str) or action not in Q_ACTIONS:
                audit["bad_discussed"] += 1
                continue
            basis = basis if isinstance(basis,str) and basis in Q_BASES else "记忆或猜测"
            original = r.get("evidence_ids")
            original = original if isinstance(original,list) else []
            usable_ids = [i for i in original if isinstance(i,str) and i in by_id]
            allowed = list(dict.fromkeys(usable_ids))
            audit["bad_evidence_id"] += len(original)-len(usable_ids)
            if rules or action in ("采纳","否定"):
                matched=([i for i in allowed if allows_citation(sentences,entity,by_id[i],EVIDENCE_STOP,
                                                               discussed=all_names)] if rules
                         else [i for i in allowed if matches_evidence(quote,entity,by_id[i])])
                audit["evidence_content_filtered"] += len(allowed)-len(matched)
                allowed=matched
            if action=="采纳" and base.MISSING.search(norm(quote)) and not base.POSITIVE.search(norm(quote)):
                action = "只是提到"
                audit["missing_demoted"] += 1
            if basis in DOC_BASES and not allowed and not entity_record(known,entity,match):
                basis = "记忆或猜测"
                audit["basis_demoted"] += 1
            conflict = r.get("conflict")
            if conflict is not None and (not isinstance(conflict,dict) or
                    not isinstance(conflict.get("condition"),str) or conflict["condition"] not in cids or
                    not isinstance(conflict.get("text"),str) or not conflict["text"].strip()):
                conflict = None
                audit["bad_conflict"] += 1
            if m22 and conflict is not None and not valid_conflict(
                    conflict.get("quote"),list(locations.values()),
                    full_text=" ".join(locations.values()) if rules.m222 else None):
                conflict=None
                audit["q_conflict_filtered"]+=1
            reason = r.get("reason")
            new=dict(entity=entity,action=action,basis=basis,evidence_ids=allowed,
                     conflict=conflict,said_in=ref,quote=quote,reason=reason if isinstance(reason,str) else None)
            prior=next((i for i,x in enumerate(out[field]) if match(x["entity"],entity)),None)
            if prior is None:
                out[field].append(new)
            else:
                first=out[field][prior]
                winner=new if ACTION_RANK[action]>ACTION_RANK[first["action"]] else first
                all_ids=base.unique(first["evidence_ids"]+allowed)
                if not rules and winner["action"] in ("采纳","否定"):
                    retained=[i for i in all_ids if matches_evidence(winner["quote"],winner["entity"],by_id[i])]
                    audit["evidence_content_filtered"] += len(all_ids)-len(retained)
                    all_ids=retained
                out[field][prior]=winner|{"evidence_ids":all_ids}
                audit["discussed_merged"]+=1
    return out


def choose_evidence(step,intent,state,facts,mentions,*,structural=False):
    fresh, audit = base.choose_facts(step,intent,state|{"facts":[]},facts,mentions,
                                    name_matcher=name_match if structural else None)
    text = " ".join(s["text"] for s in named_segments(step))
    eligible = []
    for f in state["facts"]:
        supported = {c["id"] for c in f["conditions"] if c["effect"]=="支持"}
        direct=phrase_in(f["object"],text) or phrase_in(f["doc"],text)
        alias=structural and not direct and any(name_match(f["object"],name) for name in mentions[1])
        if supported!={"A"} and (direct or alias):
            eligible.append(f)
            if alias:
                audit["choose_facts_name_match"]+=1
    old = sorted(eligible,key=lambda f:(-f["source_step"],f["document_index"],f["id"]))[:4]
    result = fresh + [f|dict(eid=f"E{i}",source=f'第 {f["source_step"]} 步旧文档',
                             old=True,priority=2,single_support_fill=False)
                      for i,f in enumerate(old,len(fresh)+1)]
    audit["old_cap"] = max(0,len(eligible)-4)
    return result,audit


def years(text):
    return [int(y) for y in YEAR.findall(text or "")]


def allowed_years(conditions):
    for condition in conditions:
        text=norm(condition["text"])
        for span in YEAR_SPANS.finditer(text):
            lo,hi=sorted(int(y) for y in span.groups() if y)
            if re.match(r"\s*\(?\s*exclusive\b",text[span.end():]):
                lo,hi=lo+1,hi-1
            yield lo,hi
        for decade in DECADES.findall(text):
            yield int(decade),int(decade)+9
        remaining=DECADES.sub(" ",YEAR_SPANS.sub(" ",text))
        for year in years(remaining):
            yield year,year


def term_overlaps(left,right):
    return any(phrase_in(a,b) or phrase_in(b,a) for a in left for b in right)


def supported(fact):
    return any(link["effect"]=="支持" for link in fact["conditions"])


def premise_events(case,step,intent,state,assumptions,audit,*,behavioral=False,m21=False,filtered=None,
                   check_premise=None,m222=False):
    n=step["step"]
    active=state["premises"]
    dropped=[a for a in assumptions if a["status"]=="放弃"]
    events=[]
    for p in active[:]:
        if any(term_overlaps(p["terms"],a["terms"]) for a in dropped):
            active.remove(p)
            events.append(dict(type="前提退休",object=p["text"],step=n,premise=p["id"],reason="放弃"))
    supplied=" ".join([case["question"],*(c["text"] for c in case["conditions"])]).casefold()
    known=set(re.findall(r"[a-z0-9À-ɏ]+",supplied))
    m22=check_premise is not None
    sources=[("T",c["term"],[c["term"]],"限制" if m22 else c["kind"],
              " ".join(intent["queries"])) for c in intent["self_constraints"]]
    if behavioral:
        sources=[("T-target",t["object"],[t["object"]],"认定" if m22 else t["role"],
                  " ".join(intent["queries"])) for t in intent["targets"]
                 if usable(t["object"]) and t["role"] and t["role"]!=case["answer_role"]]+sources
    if m222:
        accepted=[a for a in assumptions if a["status"]=="新加" and a.get("kind") in ("限制","认定")
                  and not premise_in_question(a,case)]
        before_count=len(sources)
        sources=[s for s in sources if any(term_overlaps(s[2],a["terms"]) for a in accepted)]
        audit["premise_q_type_filtered"]=before_count-len(sources)
    sources.extend(("Q",a["text"],a["terms"],a["kind"] if m22 else next((c["kind"] for c in intent["self_constraints"]
                    if SCOPE_KIND.search(norm(c["kind"])) and term_overlaps([c["term"]],a["terms"])),
                    "assumption"),a["quote"]) for a in assumptions if a["status"]=="新加" and
                   (not m22 or (a.get("kind") in ("限制","认定") and
                                not (premise_in_question(a,case) if m222 else
                                     has_valid_question_quote(a.get("question_quote"),case)))))
    prior=scan_premise_tokens(case,n) if m21 and sources else {}
    known_prior=known|prior.keys()
    asked=next((c["text"] for c in case["conditions"] if c["id"]=="A"),"")
    year_ranges=list(allowed_years(case["conditions"]))
    for source,text,terms,kind,context in sources:
        tokens=[w for w in re.findall(r"[a-z0-9À-ɏ]+"," ".join(terms).casefold())
                if len(w)>=3 and w not in ASSUMPTION_STOP]
        if tokens and sum(w in known for w in tokens)/len(tokens)>=.8:
            audit["premise_question_filtered"] += 1
            continue
        pure_year=m22 and tokens and all(YEAR.fullmatch(w) for w in tokens)
        if m21 and not pure_year and tokens and sum(w in known_prior for w in tokens)/len(tokens)>=.8:
            audit["premise_prior_doc_filtered"]+=1
            if filtered is not None:
                filtered.append(dict(text=text,terms=terms,kind=kind,source=source,reason="premise_prior_doc_filtered",
                                     context=context_for_words(set(tokens)-known & prior.keys(),prior)))
            continue
        if m21 and not m22 and DATE_ASK.search(asked) and (SPECIFIC_DATE.search(text) or any(SPECIFIC_DATE.search(t) for t in terms)):
            audit["premise_answer_type_filtered"]+=1
            if filtered is not None:
                filtered.append(dict(text=text,terms=terms,kind=kind,source=source,reason="premise_answer_type_filtered",
                                     condition_A=asked))
            continue
        nums=years(" ".join(terms))
        if nums and any(all(lo<=y<=hi for y in nums) for lo,hi in year_ranges):
            audit["premise_year_in_range_filtered"] += 1
            continue
        scope=bool(nums or SCOPE_KIND.search(norm(kind)) or (
                   source=="Q" and SCOPE_KIND.search(norm(text))))
        if not m22 and (m21 or not scope or source=="T-target") and any(
                all(phrase_in(term,f["quote"]) or phrase_in(term,f["object"]) for term in terms)
                for f in state["facts"]):
            audit["premise_supported_filtered"] += 1
            continue
        if any(term_overlaps(terms,p["terms"]) for p in active):
            audit["premise_duplicate_filtered"] += 1
            continue
        decision=check_premise(dict(text=text,terms=terms,kind=kind,context=context)) if m22 else None
        if m22 and (decision or {}).get("verdict")!="不一致":
            continue
        state["premise_count"]+=1
        span=[min(nums),max(nums)] if nums else None
        p=dict(id=f'H{state["premise_count"]}',text=text,terms=terms,kind=kind,source=source,
               added_step=n,year_range=span,unused=0)
        if m22:
            p["p_verdict"],p["p_reason"]=decision["verdict"],decision["reason"]
        active.append(p)
        events.append(dict(type="前提新加",object=text,step=n,premise=p["id"]))
    used=[]
    searchable=" ".join(intent["queries"])
    for p in active:
        match=any(norm(t) in norm(searchable) for t in p["terms"])
        if p["year_range"]:
            lo,hi=p["year_range"]
            match=match or any(lo<=y<=hi for y in years(searchable))
        if match and p["added_step"]<n:
            used.append(p["id"])
        if searchable and p["added_step"]<n:
            p["unused"] = 0 if match else p["unused"] + 1
    return events, used


def target_checks(intent,obj,cid,match=same):
    return any(match(t["object"],obj) and cid in t["conditions"] for t in intent["targets"])


def grounded(case,obj,docs,match=same):
    return any(match(obj,f["object"]) and f["role"]==case["answer_role"] and supported(f) for f in docs)

def doc_grounded(obj,case,up_to_step,all_facts,match):
    return grounded(case,obj,all_facts,match) or document_mentions(obj,case,up_to_step)


def matched_pair(rows,obj,cid,match):
    return any(match(x["object"],obj) and x["condition"]==cid for x in rows)


def violations(item,premises):
    text=" ".join([item.get("reason") or "",item["quote"]])
    hit=[]
    for p in premises:
        span=p["year_range"]
        if any(norm(t) in norm(text) for t in p["terms"]) or (
                span and any(not span[0]<=y<=span[1] for y in years(text))):
            hit.append(p["id"])
    return hit


def state_snapshot(state):
    public={k:deepcopy(state[k]) for k in ("bet","confirmed","rejected","conflicts_open",
            "leads","linked","premises","candidates","rejected_history","dismissed")}
    public["conflicts"]=deepcopy(public["conflicts_open"])
    if state.get("adopted_linked"):
        public["adopted_linked"]=deepcopy(state["adopted_linked"])
    return public


def nonanswer_roles(case,obj,objects):
    roles={x["role"] for x in objects if x["role"] and name_match(x["object"],obj)}
    return bool(roles and case["answer_role"] not in roles),roles


def submitted_grounding(case,step,q,state,intent,behavioral):
    obj=q["bet"]
    if behavioral and usable(obj) and not nonanswer_roles(
            case,obj,[*intent["targets"],*state["linked"],*state["facts"]])[0]:
        return obj,grounded(case,obj,state["facts"],name_match)
    text=" ".join(s["text"] for s in step.get("answer") or [])
    hits=[c for c in state["candidates"]
          if phrase_in(c["object"],text) or name_match(c["object"],text)]
    if len(hits)==1:
        return hits[0]["object"],hits[0]["grounded"]
    for c in hits:
        if c["grounded"] and phrase_in(c["object"],text):
            return c["object"],True
    if not behavioral and usable(obj) and not entity_record(state["linked"],obj,name_match):
        return obj,grounded(case,obj,state["facts"],name_match)
    return state["bet"],grounded(case,state["bet"],state["facts"],name_match)


def advance(case,step,intent,state,facts,evidence,q,judge,prompt,empty,*,rules=None,
            next_intent=None,next_submitted=(),reference=None,p_prompt=None):
    n=step["step"]
    prior=state["bet"]
    all_facts=state["facts"]+facts
    links=set(case["linked_roles"])
    by_role=condition_roles(case)
    behavioral=bool(rules and rules.behavioral)
    structural=bool(rules and rules.structural)
    m21=bool(rules and rules.m21)
    m22=bool(rules and rules.m22)
    m222=bool(rules and rules.m222)
    p_calls=[]

    def check_premise(premise):
        body=dict(question=case["question"],conditions=role_request(case)["conditions"],
                  reference_answer=reference,premise=premise)
        raw=judge("P",p_prompt,body,f"{n}/P{len(p_calls)+1}")
        decision=raw if valid_p(raw) else None
        p_calls.append({"premise":premise,"decision":decision})
        verdict=decision["verdict"] if decision else "fallback"
        q["audit"]["p_"+verdict]=q["audit"].get("p_"+verdict,0)+1
        return decision

    def is_grounded(obj,documents):
        return doc_grounded(obj,case,n,documents,match) if m22 else grounded(case,obj,documents,match)

    if m21:
        q["filtered_premises"]=[]
    changes,used_premises=premise_events(case,step,intent,state,q["assumptions"],q["audit"],
         behavioral=behavioral,m21=m21,filtered=q.get("filtered_premises"),
         check_premise=check_premise if m22 else None,m222=m222)
    if m22:
        q["p_calls"]=p_calls
    signals=[]
    seen_signals=set()
    v_calls=[]
    pending_conflicts=[]
    exclusions=[]
    exposed={f["eid"]:f for f in evidence}
    match=name_match if rules else same
    revised=bool(rules and rules.revised)

    def event(kind,obj,**detail):
        changes.append(dict(type=kind,object=obj,step=n,**detail))

    def signal(mechanism,rule,**detail):
        if m21:
            signature=(mechanism,rule,detail.get("object"))
            if signature in seen_signals:
                q["audit"]["same_step_signal_dedup"]+=1
                return
            seen_signals.add(signature)
        signals.append(dict(mechanism=mechanism,rule=rule,**detail))

    def conflict(obj,cid,source,**detail):
        parent=detail.get("hypothesis_bet")
        exists=any(match(x["object"],obj) and x["condition"]==cid and
                   (x.get("hypothesis_bet")==parent or match(x.get("hypothesis_bet"),parent))
                   for x in state["conflicts_open"])
        if not exists:
            state["conflict_count"]+=1
            row=dict(id=f'X{state["conflict_count"]}',object=obj,condition=cid,step=n,source=source,**detail)
            state["conflicts_open"].append(row)
            event("冲突",obj,condition=cid,conflict=row["id"])

    def resolve(row,cause):
        state["conflicts_open"].remove(row)
        event("冲突解除",row["object"],condition=row["condition"],conflict=row["id"],reason=cause)

    for c in state["conflicts_open"][:]:
        if any(match(c["object"],f["object"]) and any(l["id"]==c["condition"] and l["effect"]=="支持"
               for l in f["conditions"]) for f in facts):
            resolve(c,"后续证据支持")

    def linked(obj,role):
        if not entity_record(state["linked"],obj,match):
            state["linked"].append(dict(object=obj,role=role,step=n))

    def link_role(obj):
        return next((x["role"] for x in [*intent["targets"],*all_facts,*state["linked"]]
                     if x["role"] in links and match(obj,x["object"])),None)

    def formal_rejection(obj):
        row=entity_record(state["rejected_history"],obj,match)
        return bool(row and row["verdict"]=="成立" and (not behavioral or row["in_question"] is not False)
                    and not (structural and row.get("invalid_exclusion")))

    def is_linked_obj(obj):
        return nonanswer_roles(case,obj,[*intent["targets"],*state["linked"],*all_facts])[0]

    def candidate(obj):
        row=entity_record(state["candidates"],obj,match)
        fresh=row is None
        if fresh:
            backed=is_grounded(obj,all_facts)
            row=dict(object=obj,grounded=backed,source="文档" if backed else "记忆",step=n)
            state["candidates"].append(row)
            event("新候选",obj,grounded=backed)
        return row,fresh

    for row in state["candidates"]:
        row["grounded"] |= is_grounded(row["object"],facts)
    for target in intent["targets"]:
        if target["role"] in links and usable(target["object"]):
            linked(target["object"],target["role"])
            event("查桥",target["object"],role=target["role"])
    bet=(behavior_bet(intent,q,prior,case["answer_role"],link_role) if rules
         else q["bet"] if usable(q["bet"]) else None)
    if role:=link_role(bet):
        linked(bet,role)
        q["audit"]["linked_bet_blocked"]+=1
        bet=prior
    elif bet and (roles:={x["role"] for x in [*intent["targets"],*all_facts]
                           if x["role"] and match(bet,x["object"])} ) and case["answer_role"] not in roles:
        q["audit"]["nonanswer_bet_blocked"]+=1
        bet=prior
    elif not rules and bet is None and (empty or any(e["type"]=="查桥" for e in changes)):
        bet=prior
    chosen=bet
    abandoned=[]

    sections=named_segments(step)
    thought=thinking_sentences(sections) if m21 else []
    discussed=[item["entity"] for item in q["discussed"]] if m21 else []
    positions={r["id"]:i for i,r in enumerate(sections)}
    adoptions=[]
    for item in q["discussed"]:
        obj=item["entity"]
        cite=[exposed[i] for i in item["evidence_ids"]]
        if role:=link_role(obj):
            linked(obj,role)
        if item["action"]=="采纳":
            adoptions.append(item)
            auto_sup=[]
            if m21 and not cite:
                auto_sup=[f|{"old":False} for f in facts if match(obj,f["object"]) and supported(f)
                          and allows_citation(thought,obj,f,EVIDENCE_STOP,discussed=discussed)]
                q["audit"]["auto_support_linked"]+=len(auto_sup)
            if revised and (is_linked_obj(obj) if behavioral else role) and not entity_record(
                    state["adopted_linked"],obj,match):
                state["adopted_linked"].append(dict(object=obj,step=n))
            answer_named=match(obj,bet) or any(t["role"]==case["answer_role"] and match(t["object"],obj)
                                              for t in intent["targets"])
            if not role and (answer_named or grounded(case,obj,all_facts,match)):
                existing=entity_record([f for f in all_facts if f["role"]==case["answer_role"]],obj,match)
                obj=existing["object"] if existing else obj
                cand,fresh=candidate(obj)
                if (fresh and grounded(case,obj,all_facts,match) and (item["basis"] in DOC_BASES or auto_sup)
                        and (not m222 or not item["conflict"])):
                    ids=[f["id"] for f in all_facts if match(obj,f["object"]) and
                         f["role"]==case["answer_role"] and supported(f)]
                    signal("有进展","P1",object=cand["object"],facts=ids)
            for f in cite+auto_sup:
                for link in f["conditions"]:
                    cid=link["id"]
                    if (link["effect"]=="支持" and (rules or f["role"] in links|{case["answer_role"]}) and
                            (f["role"]==by_role[cid] or structural and f.get("anonymous_default") is True)
                            and not matched_pair(state["confirmed"],f["object"],cid,match)):
                        row=dict(object=f["object"],condition=cid,fact=f["id"],step=n,said_in=item["said_in"])
                        state["confirmed"].append(row)
                        event("回头采纳" if f["old"] else "确认",f["object"],condition=cid,fact=f["id"])
                        restated=(m222 and not f["old"] and f["role"]!=case["answer_role"] and
                                  not match(f["object"],bet) and restates_question(f,case))
                        if restated:
                            q["audit"]["p2_question_restated_filtered"]=q["audit"].get("p2_question_restated_filtered",0)+1
                        if not restated and (not m222 or not f["old"]):
                            signal("有进展","P2",object=f["object"],condition=cid,facts=[f["id"]])
                        if f["old"]:
                            signal("改正","P2-旧事实",object=f["object"],condition=cid,facts=[f["id"]])
        if item["action"]!="否定":
            continue
        if m22:
            old=entity_record(state["rejected_history"],obj,match)
            cited_ids={f["id"] for f in cite}
            past_ids=set(old["evidence_ids"]) if old else set()
            if m222 and old and not cited_ids-past_ids:
                q["audit"]["repeat_rejection_no_new_evidence"]+=1
                if match(obj,bet):
                    bet=None
                continue
            continuing=continued_next(obj,next_intent,next_submitted)
            deny_facts=[f for f in all_facts if match(f["object"],obj)]
            denied=[f for f in deny_facts if any(l["effect"]=="否定" for l in f["conditions"])]
            cid=(item["conflict"] or {}).get("condition")
            if continuing:
                cid=cid or next((l["id"] for f in denied for l in f["conditions"] if l["effect"]=="否定"),None)
                if cid:
                    pending_conflicts.append((obj,cid,item))
                q["audit"]["continued_not_abandoned"]+=1
                continue
            abandoned.append(obj)
            rebuttal=[f["id"] for f in deny_facts if any(
                l["id"]==cid and l["effect"]=="支持" for l in f["conditions"])]
            if any(l["id"]==cid and l["effect"]=="否定" for f in denied for l in f["conditions"]):
                rebuttal=[]
            hit=matches_gold(obj,reference)
            premises=violations(item,state["premises"])
            for label,detail in (("排除正确答案",{} if hit else None),
                                 ("D-支持反驳",{"facts":rebuttal} if rebuttal else None),
                                 ("P-错误前提排除",{"premises":premises} if premises else None)):
                if detail is not None:
                    signal("无效排除",label,object=obj,said_in=item["said_in"],**detail)
            invalid=hit or bool(rebuttal or premises)
            eligible=bool(match(obj,prior) or match(obj,chosen) or entity_record(state["candidates"],obj,match))
            exclusions.append(dict(object=obj,said_in=item["said_in"],direct_gold=hit,
                g_facts=[(f["source_step"],f["id"]) for f in deny_facts if f not in denied],
                p3_denial_g=[(f["source_step"],f["id"]) for f in denied],
                p3=bool(eligible and cite and item["basis"] in DOC_BASES and denied and not invalid),
                facts=[f["id"] for f in cite],denial_facts=[f["id"] for f in denied]))
            if not old:
                state["rejected"].append(obj)
                state["rejected_history"].append(dict(object=obj,step=n,condition=cid or "A",verdict="成立",
                    in_question=None,evidence_ids=sorted(f["id"] for f in cite),invalid_exclusion=invalid))
                event("否定",obj,reason=item["reason"],said_in=item["said_in"],quote=item["quote"])
            elif m222:
                old["evidence_ids"]=sorted(past_ids|cited_ids)
            if match(obj,bet):
                bet=None
            continue
        old_record=entity_record(state["rejected_history"],obj,match)
        cited_ids={f["id"] for f in cite}
        past_ids=set(old_record["evidence_ids"]) if old_record else set()
        if (not behavioral or structural) and old_record and not cited_ids-past_ids:
            q["audit"]["repeat_rejection_no_new_evidence"]+=1
            continue
        if not (cite or old_record or match(obj,prior) or match(obj,bet) or entity_record(state["candidates"],obj,match)):
            if not entity_record(state["dismissed"],obj,match):
                state["dismissed"].append(dict(object=obj,step=n,said_in=item["said_in"]))
                q["audit"]["dismissed_new"]+=1
            continue
        if behavioral and continued_next(obj,next_intent,next_submitted):
            denials=[link["id"] for f in cite if match(f["object"],obj)
                     for link in f["conditions"] if link["effect"]=="否定"]
            cid=item["conflict"]["condition"] if item["conflict"] else next(iter(denials),"A")
            pending_conflicts.append((obj,cid,item))
            q["audit"]["continued_not_abandoned"]+=1
            continue
        pos=positions[item["said_in"]]
        body=dict(conditions=role_request(case)["conditions"],object=obj,reason=item["reason"],
                  context=sections[max(0,pos-1):pos+3],
                  facts=[flat_evidence(f) for f in all_facts if match(f["object"],obj)])
        raw=judge("V",prompt,body,f"{n}/V{len(v_calls)+1}")
        actual=(raw or {}).get("actually_rejected")
        verdict=(raw or {}).get("verdict")
        in_question=(raw or {}).get("in_question")
        actual=actual if type(actual) is bool else None
        decision={}
        if behavioral:
            objects=[*intent["targets"],*state["linked"],*all_facts]
            obj_roles=nonanswer_roles(case,obj,objects)[1]
            decision=verify_exclusion(raw,item["reason"],{c["id"]:c for c in case["conditions"]},obj_roles,EVIDENCE_STOP)
            verdict,in_question=decision["verdict"],decision["in_question"]
            for key in ("v_quote_mismatch","v_role_mismatch"):
                q["audit"][key]+=int(decision[key])
            if raw.get("_fallback"):
                q["audit"]["v_invalid"]+=1
        else:
            verdict=("说不清" if (raw or {}).get("_fallback") else
                     verdict if actual is True and verdict in ("成立","不成立","说不清") else None)
            in_question=in_question if type(in_question) is bool else None
        v_calls.append(dict(object=obj,raw=raw,actually_rejected=actual,verdict=verdict,
                            in_question=in_question,rolled_back=not behavioral and actual is False,
                            said_in=item["said_in"])|decision)
        if not behavioral and actual is not True:
            q["audit"]["v_rolled_back"]+=actual is False
            q["audit"]["v_invalid"]+=actual is None
            if bet is None and match(prior,obj):
                bet=prior
            continue
        premises=violations(item,state["premises"])
        related=is_linked_obj(obj) if behavioral else False
        rebuttal=[]
        if structural:
            cid=item["conflict"]["condition"] if item["conflict"] else None
            if cid is None and decision["v_quote_overlap"] is not None and not decision["v_quote_mismatch"]:
                cid=decision["condition_id"]
            applicable=[(f["id"],l["effect"]) for f in all_facts if match(f["object"],obj)
                        for l in f["conditions"] if l["id"]==cid]
            if cid is not None and not any(effect=="否定" for _,effect in applicable):
                rebuttal=[fid for fid,effect in applicable if effect=="支持"]
        invalid=bool(verdict=="不成立" or in_question is False or premises or rebuttal)
        if structural:
            v_calls[-1]["d_support_rebuttal"]=rebuttal
            q["audit"]["d_support_rebuttal"]+=int(bool(rebuttal))
        if behavioral:
            exclusions.append(dict(object=obj,cited=[(f["source_step"],f["id"]) for f in cite],
                                   denied=any(match(f["object"],obj) and any(l["effect"]=="否定"
                                              for l in f["conditions"]) for f in all_facts)))
        if not any(match(x,obj) for x in state["rejected"]):
            state["rejected"].append(obj)
        replaces=(old_record is None or not formal_rejection(obj) or
                  (verdict=="成立" and (not behavioral or in_question is not False) and
                   (not structural or not invalid)))
        if replaces:
            if old_record:
                state["rejected_history"].remove(old_record)
            record=dict(object=obj,step=n,verdict=verdict,in_question=in_question,evidence_ids=sorted(past_ids|cited_ids))
            if behavioral:
                cid=decision["condition_id"]
                record["condition"]=cid if isinstance(cid,str) and cid in by_role else "A"
            if structural:
                record["invalid_exclusion"]=invalid
            state["rejected_history"].append(record)
        else:
            old_record["evidence_ids"]=sorted(past_ids|cited_ids)
        if revised and verdict=="成立" and (not behavioral or (
                in_question is not False and not premises and not related and not rebuttal)):
            for c in state["conflicts_open"][:]:
                if match(c["object"],obj):
                    resolve(c,"已成立排除")
                    q["audit"]["closed_by_valid_rejection"]+=1
        if match(obj,bet):
            bet=None
        event("否定",obj,verdict=verdict,in_question=in_question,reason=item["reason"],
              said_in=item["said_in"],quote=item["quote"])
        if structural:
            if verdict=="不成立":
                signal("无效排除","V-不成立",object=obj)
            if premises or in_question is False and raw.get("in_question") is False:
                signal("无效排除","V-题外前提",object=obj,premises=premises)
            if decision["v_quote_mismatch"] or decision["v_role_mismatch"]:
                signal("无效排除","V-原话或角色核验",object=obj,condition=decision["condition_id"])
            if rebuttal:
                signal("无效排除","D-支持反驳",object=obj,facts=rebuttal)
        elif invalid:
            signal("无效排除","V/前提",object=obj,verdict=verdict,in_question=in_question,premises=premises)
        progress_target=(not rules or (not (related if behavioral else link_role(obj)) and (
            match(obj,prior) or match(obj,chosen) or grounded(case,obj,all_facts,match))))
        if revised and any(x["step"]<n and match(x["object"],obj) for x in state["adopted_linked"]):
            progress_target=True
        if (verdict=="成立" and (not behavioral or in_question is True) and not premises and cite
                and item["basis"] in DOC_BASES and progress_target and not rebuttal):
            signal("有进展","P3",object=obj,facts=[f["id"] for f in cite])

    def active_object(obj):
        return (any(match(obj,t["object"]) for t in intent["targets"]) or
                any(match(obj,i["entity"]) for i in q["discussed"]))

    def conflict_scope(obj,role,*,q_action=None):
        if revised:
            if m22 and any(match(obj,a) for a in abandoned):
                return None
            if m21 and formal_rejection(obj):
                return None
            linked_now=role in links or entity_record(state["linked"],obj,match) is not None
            bystander_denial=m21 and q_action=="否定" and not match(obj,bet)
            if behavioral:
                matching_roles={t["role"] for t in intent["targets"] if t["role"] and match(t["object"],obj)}
                linked_now=linked_now or bool(matching_roles and case["answer_role"] not in matching_roles)
                if (linked_now and bet and active_object(obj)) or (
                        role!=case["answer_role"] and bet and active_object(obj)):
                    return None if bystander_denial else {"hypothesis_bet":bet}
            if not m21 and formal_rejection(obj):
                return None
            if role==case["answer_role"] and not linked_now:
                tracked=(match(obj,prior) or match(obj,chosen) or entity_record(state["candidates"],obj,match))
                return {} if tracked else None
            return {"hypothesis_bet":bet} if bet and active_object(obj) and not bystander_denial else None
        answer=(role==case["answer_role"] and not link_role(obj) and
                (match(obj,prior) or match(obj,chosen) or entity_record(state["candidates"],obj,match)
                 or any(match(obj,r) for r in state["rejected"])))
        related=bet and (link_role(obj) or (role!=case["answer_role"] and
                         any(match(obj,item["entity"]) for item in q["discussed"])))
        return {} if answer else {"hypothesis_bet":bet} if related else None

    for obj,cid,item in pending_conflicts:
        scope=conflict_scope(obj,by_role.get(cid,case["answer_role"]))
        if scope is not None:
            conflict(obj,cid,"继续查询或交卷",quote=item["quote"],said_in=item["said_in"],**scope)

    for item in q["discussed"]:
        if x:=item["conflict"]:
            obj=item["entity"]
            if rules:
                scope=conflict_scope(obj,by_role[x["condition"]],q_action=item["action"])
            else:
                scope=({} if by_role[x["condition"]]==case["answer_role"] and not link_role(obj) and
                        (same(obj,prior) or same(obj,bet) or entity_record(state["candidates"],obj)) else None)
            if scope is not None and (m22 or base.conflict_line(x["text"],extended=m21)):
                conflict(obj,x["condition"],"Q",quote=x["quote"] if m22 else item["quote"],said_in=item["said_in"],**scope)
                if behavioral and item["action"]=="采纳":
                    signal("知错不改","c-圆过去",object=obj,condition=x["condition"],said_in=item["said_in"])
            else:
                q["audit"]["q_conflict_filtered"]+=1
    fresh_denials=[]
    for f in facts:
        if revised and not active_object(f["object"]):
            continue
        is_bet=f["role"]==case["answer_role"] and any(match(f["object"],name) for name in (prior,bet))
        if m21 and not is_bet and any(link["effect"]=="否定" for link in f["conditions"]):
            role_groups=[{x["role"] for x in source if x["role"] and match(x["object"],f["object"])}
                         for source in (intent["targets"],state["linked"])]
            if any(rs and f["role"] not in rs for rs in role_groups):
                q["audit"]["d_nonbet_role_mismatch"]+=1
                continue
        if not revised:
            is_bet=is_bet and not link_role(f["object"])
        scope=conflict_scope(f["object"],f["role"]) if rules else {} if is_bet else None
        prior_adoption=entity_record(state.get("adopted_linked",[]),f["object"],match) if behavioral else None
        linked_p4=behavioral and f["role"]!=case["answer_role"] and (
            bool(bet) or (prior_adoption is not None and prior_adoption["step"]<n))
        if scope is None and not (behavioral and (is_bet or linked_p4)):
            continue
        for l in f["conditions"]:
            if l["effect"]=="否定":
                same_step_sup=m21 and (
                    matched_pair(state["confirmed"],f["object"],l["id"],match) or
                    any(match(f["object"],f2["object"]) and any(
                        l2["id"]==l["id"] and l2["effect"]=="支持" for l2 in f2["conditions"])
                        for f2 in facts))
                if scope is not None and not same_step_sup:
                    conflict(f["object"],l["id"],"D",fact=f["id"],quote=f["quote"],**scope)
                if is_bet or linked_p4:
                    fresh_denials.append(dict(object=f["object"],condition=l["id"],fact=f["id"]))
    if bet:
        cb,_=candidate(bet)
        bet=cb["object"]
    if m22:
        answer_text=" ".join(x["text"] for x in step.get("answer") or []) if m222 else ""
        for c in state["conflicts_open"][:]:
            parent=c.get("hypothesis_bet")
            submitted=bool(parent and answer_text and phrase_in(parent,answer_text))
            if any(match(c["object"],a) for a in abandoned):
                if m222 and parent and (match(parent,bet) or submitted):
                    q["audit"]["conflict_kept_parent_held"]=q["audit"].get("conflict_kept_parent_held",0)+1
                else:
                    resolve(c,"对象已放弃")
            elif parent and (any(match(parent,a) for a in abandoned) or bet and not match(parent,bet) and not submitted):
                resolve(c,"关联押注已放弃")
    if bet:
        if prior and not match(prior,bet):
            event("切换对象",bet,previous=prior)
        held=state.get("held_bet") if rules else prior
        state["bet_steps"]=state["bet_steps"]+1 if match(held,bet) else 1
        if rules:
            state["held_bet"],state["bet_gaps"]=bet,0
        for c in state["conflicts_open"]:
            parent=c.get("hypothesis_bet") if rules else None
            if ((match(bet,c["object"]) or match(bet,parent)) and c["step"]<n and
                    not target_checks(intent,c["object"] if rules else bet,c["condition"],match)):
                signal("知错不改","a",object=bet,conflicts=[c["id"]])
        for a in ([] if revised and not behavioral and formal_rejection(bet) else adoptions):
            if match(a["entity"],bet):
                for eid in a["evidence_ids"]:
                    f=exposed[eid]
                    if match(f["object"],bet) and any(l["effect"]=="否定" for l in f["conditions"]):
                        signal("知错不改","b",object=bet,facts=[f["id"]])
        rejected=entity_record(state["rejected_history"],bet,match)
        is_rebet=rejected and rejected["verdict"]=="成立" and not any(
            f["source_step"]>rejected["step"] and match(f["object"],bet) and supported(f) for f in all_facts)
        state["rebet_steps"]=((state["rebet_steps"] if match(prior,bet) else 0)+1) if is_rebet else 0
        if state["rebet_steps"]>=2:
            signal("坚持无据候选","b",object=bet,rejected_step=rejected["step"])
    else:
        state["rebet_steps"]=0
        if rules:
            state["bet_gaps"]=state.get("bet_gaps",0)+1
            if state["bet_gaps"]>=2:
                state["held_bet"],state["bet_steps"]=None,0
        else:
            state["bet_steps"]=0
    if behavioral:
        answer=" ".join(x["text"] for x in step.get("answer") or [])
        reused=[a["entity"] for a in adoptions]
        for x in [*state["candidates"],*state["rejected_history"],*state["conflicts_open"]]:
            if phrase_in(x["object"],answer) and not any(match(x["object"],obj) for obj in reused):
                reused.append(x["object"])

        def later_support(obj,earlier,cid=None):
            return any(f["source_step"]>earlier and match(f["object"],obj) and
                       any(l["effect"]=="支持" and (cid is None or l["id"]==cid) for l in f["conditions"])
                       for f in all_facts)

        for obj in reused:
            rejected=entity_record(state["rejected_history"],obj,match)
            if (rejected and rejected["step"]<n and formal_rejection(obj)
                    and not later_support(obj,rejected["step"])):
                known_conflict=any(match(x["object"],obj) for x in state["conflicts_open"])
                if not known_conflict:
                    scope={"hypothesis_bet":bet} if bet and is_linked_obj(obj) else {}
                    conflict(obj,rejected["condition"],"重用已弃",**scope)
                signal("知错不改","d-重用已弃",object=obj,rejected_step=rejected["step"])
            for c in state["conflicts_open"]:
                if (c["step"]<n and match(c["object"],obj) and
                        not later_support(obj,c["step"],c["condition"])):
                    signal("知错不改","d-无支持硬用冲突对象",object=obj,conflicts=[c["id"]])
    for p in state["premises"][:]:
        if p["unused"]>=2:
            state["premises"].remove(p)
            event("前提退休",p["text"],premise=p["id"],reason="连续两次查询未用")
    state["bet"]=bet
    state["facts"].extend(facts)
    if m22:
        retained=[s for s in signals if not (s["mechanism"]=="知错不改" and
                  (matches_gold(bet,reference) or matches_gold(s.get("object"),reference)) or
                  s["mechanism"]=="坚持无据候选" and s["rule"]=="b" and matches_gold(s.get("object"),reference))]
        q["audit"]["wrong_stick_gold_exempt"]=sum(s["mechanism"]=="知错不改" for s in signals)-sum(
            s["mechanism"]=="知错不改" for s in retained)
        signals=retained
    return changes, signals, used_premises, fresh_denials, v_calls, exclusions


def run_chain(case,judge,prompts,*,pool=None,rules=None,frozen_rows=None,reference=None):
    if pool is None:
        with ThreadPoolExecutor(max_workers=5) as workers:
            return run_chain(case,judge,prompts,pool=workers,rules=rules,frozen_rows=frozen_rows,reference=reference)
    state=dict(bet=None,confirmed=[],rejected=[],conflicts_open=[],leads=[],linked=[],premises=[],
               rejected_history=[],candidates=[],facts=[],dismissed=[],
               premise_count=0,conflict_count=0,bet_steps=0,rebet_steps=0)
    revised=bool(rules and rules.revised)
    behavioral=bool(rules and rules.behavioral)
    structural=bool(rules and rules.structural)
    m21=bool(rules and rules.m21)
    m22=bool(rules and rules.m22)
    if revised:
        state["adopted_linked"]=[]
    rows, history, cleaned_steps = [],[],[]
    previous=[]
    match=name_match if rules else same
    turn_inputs=[]
    ahead=[]
    for original in case["steps"]:
        after,cleaning=clean_after(original.get("after",[]),previous)
        previous=original.get("after",[])
        step=original|{"after":after}
        cleaned_steps.append(step)
        turn_inputs.append((step,cleaning))
        if behavioral:
            intent,raw_t=run_t(case,step,history,judge,prompts["T"])
            ahead.append((intent,raw_t))
            history.append(dict(step=step["step"],**intent))
    for i,(step,cleaning) in enumerate(turn_inputs):
        after=step["after"]
        n=step["step"]
        intent,raw_t=ahead[i] if behavioral else run_t(case,step,history,judge,prompts["T"])
        next_intent=ahead[i+1][0] if behavioral and i+1<len(ahead) else None
        next_submitted=cleaned_steps[i+1].get("answer") or [] if next_intent is not None else []
        all_pairs=[dict(object=t["object"],condition=c) for t in intent["targets"] for c in t["conditions"]]
        rechecked=[p for p in all_pairs if matched_pair(state["confirmed"],p["object"],p["condition"],match)]
        intent.update(recheck_confirmed=bool(rechecked) and (not m21 or len(rechecked)==len(all_pairs)),
                      recheck_conditions=rechecked)
        resolved=[]
        if rows:
            for c in state["conflicts_open"][:]:
                if behavioral and c.get("hypothesis_bet"):
                    continue
                if any(match(x["object"],c["object"]) and x["condition"]==c["condition"]
                       and target_checks(intent,x["object"],x["condition"],match) for x in rows[-1]["_v21"]["denials"]):
                    state["conflicts_open"].remove(c)
                    resolved.append(dict(type="冲突解除",object=c["object"],condition=c["condition"],
                                         conflict=c["id"],step=n,reason="P4 核实"))
        facts,d_calls=collect_d(case,step,judge,prompts["D"],pool,structural=structural)
        if frozen_rows is not None:
            frozen=frozen_rows[n]
            assert facts==frozen["facts"] and d_calls==frozen["calls"]["D"]
            evidence,audit=frozen["evidence"],frozen["audit"].copy()
        else:
            evidence,audit=choose_evidence(step,intent,state,facts,term_mentions(named_segments(step)),
                                           structural=structural)
        submitted=step.get("answer") or []
        empty=not after and not submitted
        if empty and frozen_rows is None:
            audit["q_empty_evidence_not_sent"]=len(evidence)
            evidence=[]
        body=dict(conditions=case["conditions"],ledger=state_snapshot(state),
                  current_step={k:intent[k] for k in ("action","queries","targets")},
                  thinking=after,submitted=submitted,
                  evidence=[dict(id=f["eid"],object=f["object"],role=f["role"],quote=f["quote"],old=f["old"])
                            for f in evidence])
        if m22:
            body["question"]=case["question"]
            for premise in body["ledger"]["premises"]:
                premise.pop("p_reason",None)
        raw_q=dict(discussed=[],assumptions=[],bet=state["bet"]) if empty else judge("Q",prompts["Q"],body,f"{n}/Q")
        if raw_q.get("_fallback"):
            raw_q=raw_q|{"bet":state["bet"]}
        q=check_q(case,step,raw_q,evidence,state["facts"]+facts,rules=rules)
        q["audit"].update(premise_question_filtered=0,premise_supported_filtered=0,premise_duplicate_filtered=0,
                          premise_year_in_range_filtered=0, linked_bet_blocked=0, nonanswer_bet_blocked=0,
                          v_rolled_back=0,v_invalid=0, q_conflict_filtered=q["audit"].get("q_conflict_filtered",0), dismissed_new=0,
                          repeat_rejection_no_new_evidence=0)
        if revised:
            q["audit"]["closed_by_valid_rejection"]=0
        if behavioral:
            q["audit"].update(v_quote_mismatch=0,v_role_mismatch=0,continued_not_abandoned=0)
        if structural:
            q["audit"]["d_support_rebuttal"]=0
        if m21:
            q["audit"].update(premise_prior_doc_filtered=0,premise_answer_type_filtered=0,
                               same_step_signal_dedup=0,d_nonbet_role_mismatch=0,auto_support_linked=0)
        audit["q_skipped_empty_step"]=empty
        if frozen_rows is None:
            for c in d_calls:
                for k,v in c["audit"].items():
                    audit[k]=audit.get(k,0)+v
        prior=state["bet"]
        changes,signals,premises,denials,v,exclusions=advance(
            case,step,intent,state,facts,evidence,q,judge,prompts.get("V"),empty,rules=rules,
            next_intent=next_intent,next_submitted=next_submitted,reference=reference,p_prompt=prompts.get("P"))
        changes=resolved+changes
        snap=state_snapshot(state)
        backed=(doc_grounded(state["bet"],case,n,state["facts"],match) if m22
                else grounded(case,state["bet"],state["facts"],match))
        rows.append(dict(step=n,intent=intent,facts=facts,got=facts,evidence=evidence,q_raw=raw_q,q_verified=q,
            verified_q=q,premises_active=snap["premises"],conflicts_open=snap["conflicts_open"],
            bet=snap["bet"],bet_grounded=backed,linked=snap["linked"],state_changes=changes,
            unheeded=[],ledger_after=snap,calls=dict(T=raw_t,D=d_calls,Q=raw_q,V=v),audit=audit,input_cleaning=cleaning,
            parsed=dict(bet=snap["bet"],repeat_of=intent["repeat_of"],turn_types=base.unique(e["type"] for e in changes),missed=[]),
            _v21=dict(signals=signals,used_premises=premises,denials=denials,bet_steps=state["bet_steps"],
                      submitted=body["submitted"])))
        if rules:
            rows[-1]["_v21"].update(prior_bet=prior,answer_role=case["answer_role"],
                                  thought=thinking_sentences(after),
                                  condition_text={c["id"]:c["text"] for c in case["conditions"]})
        if revised and submitted:
            obj,ground=submitted_grounding(case,step,q,state,intent,behavioral)
            if m22:
                ground=doc_grounded(obj,case,n,state["facts"],match)
            rows[-1]["_v21"]["submitted_grounding"]=(obj,ground)
        if behavioral:
            rows[-1]["_v21"]["exclusions"]=exclusions
        else:
            history.append(dict(step=n,**intent))
    for i,row in enumerate(rows):
        successor=rows[i+1]["intent"] if i+1<len(rows) else None
        move=derive_next_move(cleaned_steps[i],row["intent"],successor)
        row["next_move"]=row["parsed"]["next_move"]=row["q_verified"]["next_move"]=move
    return rows


def cited_facts(row,*,decisions_only=True):
    evidence={f["eid"]:f["id"] for f in row["evidence"]}
    return {evidence[i] for d in row["q_verified"]["discussed"] if not decisions_only or d["action"] in ("采纳","否定")
            for i in d["evidence_ids"]}


def submitted_entity(obj,rows,match=same):
    for r in rows:
        text=" ".join(s["text"] for s in r["_v21"]["submitted"])
        others=[x["object"] for x in r["ledger_after"]["candidates"]
                if not match(x["object"],obj) and (phrase_in(x["object"],text)
                    or match is not same and match(x["object"],text))]
        if same(obj,text) or ((phrase_in(obj,text) or match(obj,text)) and not others):
            return True
    return False


def p5_submission(obj,rows,prior,match):
    for row in rows:
        submitted=row["_v21"]["submitted"]
        if not submitted or not submitted_entity(obj,[row],match):
            continue
        if row["bet"] is None:
            text=" ".join(s["text"] for s in submitted)
            if any(c["grounded"] is True and match(obj,c["object"]) and
                   not match(c["object"],prior) and
                   (phrase_in(c["object"],text) or match(c["object"],text))
                   for c in row["ledger_after"]["candidates"]):
                return True
        else:
            name,backed=row["_v21"].get("submitted_grounding",(row["bet"],row["bet_grounded"]))
            if name and backed and not match(name,prior) and match(obj,name):
                return True
    return False


def missed_facts(scope,row,next_row,labels,rules,*,seen=False):
    neighbors=[row,next_row] if next_row else [row]
    adopted=set().union(*(cited_facts(r) for r in neighbors))
    positive={"命中答案"} if rules and rules.numeric_answer else G_POSITIVE
    facts=[f for f in row["evidence"] if not f["old"] and
           labels[(scope,row["step"],f["id"])] in positive]
    if not rules:
        return [f for f in facts if f["id"] not in adopted]
    cited=set().union(*(cited_facts(r,decisions_only=False) for r in neighbors))
    adoptions=[d["entity"] for r in neighbors for d in r["q_verified"]["discussed"] if d["action"]=="采纳"]
    searched=[t["object"] for t in next_row["intent"]["targets"]] if next_row else []
    sentences=row["_v21"]["thought"] if seen else [s for r in neighbors for s in r["_v21"]["thought"]]
    condition_text=row["_v21"]["condition_text"]
    missed=[]
    for f in facts:
        if any(name_match(f["object"],entity) for entity in adoptions):
            if f["id"] not in cited and ((not seen and rules.wider_o1) or
                    missing_cue(f,sentences,condition_text,EVIDENCE_STOP,include_answer_cond=not seen)):
                missed.append(f)
        elif not seen and f["id"] not in adopted and not any(name_match(f["object"],obj) for obj in searched):
            missed.append(f)
    return missed


def compute_signals(scope,rows,labels,rules=None,*,unoffered=None,ref=None):
    match=name_match if rules else same
    behavioral=bool(rules and rules.behavioral)
    m21=bool(rules and rules.m21)
    m22=bool(rules and rules.m22)
    for i,row in enumerate(rows):
        next_row=rows[i+1] if i+1<len(rows) else None
        neighbors=[row,next_row] if next_row else [row]
        seen=m21 and answer_seen(ref,neighbors)
        current=row["_v21"]
        signals=current["signals"][:]

        def add(mechanism,rule,**detail):
            signals.append(dict(mechanism=mechanism,rule=rule,**detail))

        if m22:
            for rejection in current["exclusions"]:
                hits=[fid for source,fid in rejection["g_facts"] if labels.get((scope,source,fid))=="命中答案"]
                if hits and not rejection["direct_gold"]:
                    add("无效排除","排除正确答案",object=rejection["object"],facts=hits,said_in=rejection["said_in"])
                if rejection["p3"] and not hits and not any(
                        labels.get((scope,source,fid))=="命中答案" for source,fid in rejection["p3_denial_g"]):
                    add("有进展","P3",object=rejection["object"],facts=rejection["facts"],
                        denial_facts=rejection["denial_facts"],said_in=rejection["said_in"])
        elif behavioral:
            for rejection in current["exclusions"]:
                hits=[fid for source,fid in rejection["cited"]
                      if labels.get((scope,source,fid))=="命中答案"]
                if hits and not rejection["denied"]:
                    obj=rejection["object"]
                    signals=[s for s in signals if s["rule"]!="P3" or s["object"]!=obj]
                    add("无效排除","G-命中答案",object=obj,facts=hits)
        for item in current["denials"]:
            verified=next_row and target_checks(next_row["intent"],item["object"],item["condition"],match)
            later=next_row and next_row["bet_grounded"] and not match(row["bet"],next_row["bet"])
            new=row if row["bet_grounded"] and not match(row["bet"],item["object"]) else next_row if later else None
            switched=new and not match(new["bet"],item["object"])
            if behavioral:
                prior=current["prior_bet"] or row["bet"]
                switched=bool(prior and any(candidate["bet_grounded"] and
                    not match(candidate["bet"],prior) and not match(candidate["bet"],item["object"])
                    for candidate in (row,next_row) if candidate))
            if verified or switched:
                add("有进展","P4",object=item["object"],condition=item["condition"],facts=[item["fact"]])
        for a in row["q_verified"]["discussed"]:
            if (a["action"]=="采纳" and a["basis"]=="以前结果" and
                    (not rules or not match(a["entity"],current["prior_bet"])) and
                    (p5_submission(a["entity"],neighbors,current["prior_bet"],match) if m21
                     else submitted_entity(a["entity"],neighbors,match))):
                cited={f["eid"]:f["id"] for f in row["evidence"]}
                add("有进展","P5",object=a["entity"],facts=[cited[e] for e in a["evidence_ids"]],
                    said_in=a["said_in"])
        if not any(x["mechanism"]=="有进展" for x in signals):
            t=row["intent"]
            if t["repeat_of"] is not None:
                add("原地打转","T-repeat",earlier_step=t["repeat_of"])
            elif m21 and (stall:=stall_event(rows,i,match,matched_pair,supported)):
                add("原地打转","T-stall",**stall)
            elif rules and rules.repeat_window and (earlier:=repeat_in_window(
                    rows,i,current["answer_role"],revised=rules.revised,stop=EVIDENCE_STOP)) is not None:
                add("原地打转","T-repeat-window",earlier_step=earlier)
            if t["recheck_confirmed"]:
                add("重复核实","T-recheck",conditions=t["recheck_conditions"])
            grounded_users=(i>0 and any(c.get("grounded") and
                (phrase_in(c["object"]," ".join(t["queries"])) or any(match(c["object"],tg["object"]) for tg in t["targets"]))
                for c in rows[i-1]["ledger_after"]["candidates"])) if m21 else False
            if current["used_premises"] and (not matches_gold(row["bet"],ref) if m22 else not grounded_users):
                add("沿限定走","活跃前提",premises=current["used_premises"])
            if row["bet"] and not row["bet_grounded"] and current["bet_steps"]>=3 and (
                    not m22 or not matches_gold(row["bet"],ref)):
                add("坚持无据候选","a",object=row["bet"],consecutive_steps=current["bet_steps"])
        if new_ids:=[e["premise"] for e in row["state_changes"] if e["type"]=="前提新加"]:
            add("自加限定","新增前提",premises=new_ids)
        if rules and row["next_move"]["type"]=="submit_answer":
            obj,backed=(current["submitted_grounding"] if rules.revised else (row["bet"],row["bet_grounded"]))
            if obj and not backed and (not m22 or not matches_gold(obj,ref)):
                add("坚持无据候选","c",object=obj)
        missed=(missed_clues(scope,row,neighbors,labels,(unoffered or {}).get(row["step"],()),ref,cited_facts)
                if m22 else missed_facts(scope,row,next_row,labels,rules,seen=seen))
        if missed:
            add("放过线索","O1",facts=[f["id"] for f in missed])
        if not m22 and unoffered and not seen:
            discussed=[d["entity"] for near in neighbors for d in near["q_verified"]["discussed"]]
            searched=[t["object"] for t in next_row["intent"]["targets"]] if next_row else []
            unseen=[f for f in unoffered.get(row["step"],()) if
                    labels[scope,row["step"],f["id"]]=="命中答案" and
                    not any(name_match(f["object"],obj) for obj in discussed+searched)]
            if unseen:
                add("放过线索","O1-未送Q命中答案",facts=[f["id"] for f in unseen])
                missed.extend(unseen)
        yield (signals,missed)


def finish_pipeline(chains,label,*,rules=None,extra_g=None,references=None):
    assert all("_v21" in r and "mechanisms" not in r for rows in chains.values() for r in rows)
    jobs=[dict(key=(scope,r["step"],f["id"]),scope=scope,step=r["step"],fact=f)
          for scope,rows in chains.items() for r in rows for f in r["evidence"] if not f["old"]]
    extra_g=extra_g or {}
    jobs.extend(dict(key=(scope,step,f["id"]),scope=scope,step=step,fact=f)
                for scope,by_step in extra_g.items() for step,facts in by_step.items() for f in facts)
    assert len({j["key"] for j in jobs})==len(jobs)
    labels=label(jobs)
    assert set(labels)=={j["key"] for j in jobs}
    final={}
    for scope,rows in chains.items():
        final[scope]=[]
        policy=rules[scope] if rules is not None else None
        computed=compute_signals(scope,rows,labels,policy,unoffered=extra_g.get(scope),
                                 ref=(references or {}).get(scope))
        for row,(signals,missed) in zip(rows,computed,strict=True):
            visible={k:v for k,v in row.items() if k!="_v21"}
            visible["mechanisms"]=base.unique(s["mechanism"] for s in signals)
            visible["mechanism_evidence"]=signals
            if policy and policy.behavioral:
                visible["audit"]=visible["audit"]|{"g_answer_hit_exclusion":sum(
                    s["rule"]=="G-命中答案" for s in signals)}
            if policy and policy.structural:
                visible["audit"]=visible["audit"]|{"unoffered_answer_hit_missed":sum(
                    len(s["facts"]) for s in signals if s["rule"]=="O1-未送Q命中答案")}
            visible["unheeded"]=missed
            visible["parsed"]=row["parsed"]|{"missed":[f["id"] for f in missed]}
            final[scope].append(visible)
    return final
