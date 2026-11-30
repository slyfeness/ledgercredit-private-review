"""Validation and deterministic v2 timeline derivation."""
from collections import defaultdict
import re
import unicodedata

from common import require


def norm(text):
    normalized=unicodedata.normalize("NFKC",text).casefold()
    return " ".join("".join(" " if unicodedata.category(c).startswith("P") else c
                            for c in normalized).split())


def phrase_in(quote, passage):
    needle=norm(quote)
    return bool(needle) and f" {needle} " in f" {norm(passage)} "


def id_list(value, allowed):
    return (isinstance(value,list) and all(isinstance(x,str) and x in allowed for x in value)
            and len(set(value))==len(value))


def nullable_text(value):
    return value is None or isinstance(value,str) and bool(value.strip())


def validate_conditions(row, question):
    require(isinstance(row,dict) and set(row)=={"conditions"}, "condition_object")
    conditions=row["conditions"]
    require(isinstance(conditions,list) and bool(conditions), "condition_list")
    notes=[]
    for i,c in enumerate(conditions,1):
        fields={"id","text","type","objects"}
        require(isinstance(c,dict) and fields<=set(c)<=fields|{"type_reason"}, "condition_fields")
        require(c["id"]==f"c{i}" and c["type"] in ("identity","field","peripheral"), "condition_id_or_type")
        text=c["text"]
        require(isinstance(text,str) and text.strip(),"condition_text")
        if text not in question:
            span=text.strip()
            variants=[span,span.removesuffix("."),span.removesuffix("?"),span.removesuffix(";")]
            exact=next((x for x in variants if x and question.count(x)==1),None)
            require(exact is not None,"condition_span")
            c["text"]=exact
            notes.append(f"{c['id']}:verbatim_boundary")
        require(isinstance(c["objects"],list) and all(isinstance(x,str) for x in c["objects"]),"condition_objects")
        reason=c.get("type_reason")
        if not isinstance(reason,str) or not reason.strip():
            c["type"]="peripheral"
            c["type_reason"]=""
            notes.append(f"{c['id']}:reason_missing_peripheral")
    return {"conditions":conditions,"validation_notes":notes}


def validate_call(row, index, allowed, hits, earlier):
    fields={"call_idx","primary_target","secondary_targets","target_entity","strategy_type",
            "strategy_basis","outcome","evidence","next_step_changed"}
    require(isinstance(row,dict) and set(row)==fields,"call_fields")
    require(type(row["call_idx"]) is int and row["call_idx"]==index,
            f"call_idx_mismatch: required {index}")
    primary=row["primary_target"]
    require(isinstance(primary,str) and (primary=="none" or primary in allowed),"primary_target")
    require(id_list(row["secondary_targets"],allowed-{primary}),"secondary_targets")
    require(nullable_text(row["target_entity"]),"target_entity")
    require(type(row["next_step_changed"]) is bool,"next_step_changed_not_boolean")
    kind,basis=row["strategy_type"],row["strategy_basis"]
    require(kind in ("none","new_object","opened_full_doc","changed_key_filter") and isinstance(basis,str),"strategy_type_or_basis")
    if kind=="none":
        require(basis=="","strategy_none_basis_nonempty")
    else:
        require(kind!="opened_full_doc","opened_full_doc_invalid_for_search_only")
        m=re.match(r"^Call\s+(\d+)\s*:\s*(\S.*)$",basis,re.I)
        require(m is not None and int(m[1]) in earlier,"strategy_basis_needs_a_specific_earlier_call")
    outcome,evidence=row["outcome"],row["evidence"]
    require(outcome in ("supported","refuted","partial","no_info"),"outcome_enum")
    if outcome=="no_info":
        require(evidence is None,"no_info_evidence_must_be_null")
    else:
        require(isinstance(evidence,dict) and set(evidence)=={"doc_rank","quote"},"evidence_fields")
        rank,quote=evidence["doc_rank"],evidence["quote"]
        hit=next((h for h in hits if type(rank) is int and h["doc_rank"]==rank),None)
        require(hit is not None,"evidence_doc_rank_unavailable")
        require(isinstance(quote,str) and 1<=len(quote.split())<=15,"evidence_quote_must_be_1_to_15_words")
        require(phrase_in(quote,hit["snippet"]),f"evidence_quote_wrong_rank: quote not in doc_rank {rank}")
    return row


def validate_delta(row, allowed, previous, thought):
    fields={"main_candidate_change","checking_entity","closed_add","closed_retract","quote"}
    require(isinstance(row,dict) and set(row)==fields,"round_fields")
    change=row["main_candidate_change"]
    require(isinstance(change,dict) and set(change)=={"action","value"},"candidate_change_fields")
    action,value=change["action"],change["value"]
    require(action in ("set","keep","drop"),"candidate_action")
    require(nullable_text(value) and ((value is not None)==(action=="set")),"candidate_value")
    require(nullable_text(row["checking_entity"]),"checking_entity")
    add,retract=row["closed_add"],row["closed_retract"]
    require(id_list(add,allowed) and id_list(retract,allowed) and not set(add)&set(retract),"closed_delta")
    quote=row["quote"]
    history=set(previous["closed_conditions"])
    changed=(action!="keep" or bool(set(add)-history) or bool(set(retract)&history))
    require(isinstance(quote,str),"thought_quote_type")
    if changed:
        if quote not in thought and quote.endswith(".") and thought.count(quote[:-1])==1:
            row["quote"]=quote=quote[:-1]
        require(1<=len(quote.split())<=25 and quote in thought,"thought_quote_not_verbatim")
    else:
        require(quote=="", "unchanged_thought_quote_nonempty")
    return row


def validate_entity(row):
    require(isinstance(row,dict) and set(row)=={"same_entity","reason"},"entity_fields")
    require(type(row["same_entity"]) is bool and isinstance(row["reason"],str)
            and bool(row["reason"].strip()),"entity_values")
    return row


def advance(previous, delta):
    change=delta["main_candidate_change"]
    action=change["action"]
    name=previous["main_candidate"] if action=="keep" else change["value"] if action=="set" else None
    closed=set(previous["closed_conditions"])|set(delta["closed_add"])
    closed-=set(delta["closed_retract"])
    return {"main_candidate":name,"closed_conditions":sorted(closed,key=lambda x:int(x[1:]))}


def derive(conditions,calls,rounds,entities,strict):
    required={c["id"] for c in conditions if c["type"] in ("identity","field")}
    by_round=defaultdict(list)
    for call in calls:
        by_round[call["round_id"]].append(call)
    lock = None
    for row in reversed(rounds):
        if row["status"]!="ok" or entities.get(row["state"]["main_candidate"]) is not True:
            break
        lock=row["round_id"]

    seen_support=set()
    closure=None
    for row in rounds:
        rid=row["round_id"]
        if (lock is not None and rid>=lock and row["status"]=="ok"
                and required <= seen_support|set(row["state"]["closed_conditions"])):
            closure=rid
            break
        seen_support.update(c["primary_target"] for c in by_round[rid]
                            if c["status"]=="ok" and c["fed_to_model"] and c["outcome"]=="supported")

    positions={r["round_id"]:i for i,r in enumerate(rounds)}
    adopted, missed, uncertain=[],[],[]
    for c in calls:
        if c["status"]!="ok" or c["outcome"]!="supported" or c["primary_target"]=="none":
            continue
        pos=positions[c["round_id"]]
        following=rounds[pos+1:pos+3] if c["fed_to_model"] else []
        target=c["primary_target"]
        recorded=dict(call_idx=c["call_idx"],condition=target)
        for i,row in enumerate(following):
            if row["status"]!="ok":
                continue
            delta=row["delta"]
            previous=rounds[pos+i]["state"]["closed_conditions"]
            if target in delta["closed_add"] and target not in previous:
                adopted.append({**recorded,"round_id":row["round_id"],"basis":"closed_add"})
                break
            change=delta["main_candidate_change"]
            intervening=by_round[following[0]["round_id"]] if i else []
            blocked=(bool(i) and following[0]["status"]!="ok") or any(
                prior["status"]!="ok" or (prior["outcome"] in ("supported","refuted")
                and (prior["primary_target"]==target or (
                    prior.get("target_entity") and c.get("target_entity")
                    and norm(prior["target_entity"])==norm(c["target_entity"]))))
                for prior in intervening)
            quoted=(c.get("evidence") or {}).get("quote")
            linked=c["next_step_changed"] or (quoted and phrase_in(quoted,delta.get("quote","")))
            if (not blocked and linked and change["action"]=="set"
                    and bool(c["target_entity"]) and norm(c["target_entity"])==norm(change["value"])):
                adopted.append({**recorded,"round_id":row["round_id"],"basis":"set_after_feedback"})
                break
        else:
            if any(r["status"]!="ok" for r in following):
                uncertain.append(recorded)
            else:
                missed.append(recorded)

    boundaries={r["round_id"] for r in rounds if r["status"]!="ok"
                or r["delta"]["main_candidate_change"]["action"] in ("set","drop")}
    groups,resumed,group,seen=[],[],[],set()
    prior=None
    last_round=-1

    def finish():
        if len(group)>1:
            groups.append({"primary_target":group[0]["primary_target"],
                           "calls":[c["call_idx"] for c in group]})

    for call in calls:
        accepted=call["status"]=="ok"
        primary=call.get("primary_target") if accepted else None
        current=call["round_id"]
        changed=any(last_round<r<=current for r in boundaries)
        last_round=current
        if accepted:
            if primary!="none" and primary in seen and primary!=prior:
                resumed.append(call["call_idx"])
            seen.add(primary)
            prior=primary
        quiet=(accepted and primary!="none" and call["outcome"] not in ("supported","refuted")
               and call["strategy_type"]=="none")
        if not quiet or changed or (group and primary!=group[0]["primary_target"]):
            finish()
            group=[]
        if quiet:
            group.append(call)
    finish()
    return dict(lock_round_id=lock,closure_round_id=closure,loop_groups=groups,
                repeated_call_indices=[i for g in groups for i in g["calls"][1:]],
                resumed_call_indices=resumed,adopted=adopted,retrieved_not_adopted=missed,
                adoption_unresolved=uncertain,strict_repeat_I_N_call_indices=strict)

