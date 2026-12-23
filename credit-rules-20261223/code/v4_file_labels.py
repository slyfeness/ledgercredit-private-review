"""Import stage-aligned labels without changing the sampled response."""
from collections import Counter
import re

from credit_facts import norm
from v4_text import OriginalText, blank_relations, relation_metadata

EVENT_TYPES={"P-ret","P-use","E","O","W","F+","F-"}

def relation_id(value,keys,catalog):
    if not isinstance(value,str):
        raise ValueError("Expected a canonical relation ID or title")
    if value in keys:
        return value
    ids=[f"page:{i+1}" for i,title in enumerate(catalog["titles"]) if norm(title)==norm(value)]
    if len(ids)!=1:
        raise ValueError(("Unknown or ambiguous relation",value))
    return ids[0]

def stage_number(value):
    if isinstance(value,str) and re.fullmatch(r"R[1-9][0-9]*",value):
        return int(value[1:])
    if type(value) is int and value>0:
        return value
    raise ValueError(("Expected a real assistant round",value))

def quote_location(source,quote,marker):
    if not isinstance(quote,str) or not quote:
        return []
    if marker is not None:
        if type(marker) is not int or marker<0 or not source.text.startswith(quote,marker):
            return []
        start=marker
    else:
        start=source.text.find(quote)
        if start<0 or source.text.find(quote,start+1)>=0:
            return []
    return source.location(start,start+len(quote),exact=True)

def file_labels(row,response_ids,decoder,catalog,record):
    if record["rid"]!=row["rid"] or record.get("qid",row["qid"])!=row["qid"]:
        raise ValueError(("M3 label identity mismatch",row["rid"]))
    complete=record.get("complete",False)
    if type(complete) is not bool or not isinstance(record["events"],list):
        raise ValueError("Invalid M3 record shape")
    item=catalog[row["qid"]]
    keys,weights=relation_metadata(item)
    states=blank_relations(keys,unknown=not complete)
    actions={}
    sources={}
    missing=Counter()
    observed=[]
    events=sorted(record["events"],key=lambda event:stage_number(event["round"]))
    for event in events:
        kind=event["type"]
        if kind not in EVENT_TYPES:
            raise ValueError(("Unknown M3 event type",kind))
        t=stage_number(event["round"])
        if not 1<=t<=len(row["rounds"]):
            raise ValueError(("M3 event round out of range",t))
        stage=row["rounds"][t-1]
        start,n=stage["offset"],stage["n"]
        if t not in sources:
            sources[t]=OriginalText(decoder,response_ids[start:start+n])
        quote=event.get("quote")
        positions=quote_location(sources[t],quote,event.get("char_start"))
        if not positions:
            missing["unmapped_"+kind]+=1
        if kind=="O":
            observed.append(dict(event,action=None,mapped=bool(positions)))
            continue
        rel=None
        if kind in ("P-ret","P-use"):
            rel=relation_id(event["relation"],keys,item)
            k="ret" if kind=="P-ret" else "use"
            if states[rel][k] is not None and actions[states[rel][k]]["round"]<=t:
                missing["duplicate_"+kind]+=1
                continue
        if kind in ("F+","F-"):
            supported=t==len(row["rounds"]) and row["submitted"] and (
                (kind=="F-" and row["Y"]==0) or (kind=="F+" and row["Y"]==1 and stage["a"]))
            if not supported:
                raise ValueError(("M3 final label conflicts with recorded outcome",row["rid"],kind))
        absolute=[start+p for p in positions]
        if absolute:
            aid=f"{t}:p:{absolute[0]}:{absolute[-1]}"
        else:
            aid=f"{t}:unmapped:{kind}:{event.get('action_id',quote or rel or len(observed))}"
        action=actions.setdefault(aid,dict(round=t,tags=[],locations=absolute,cost=0,relations=[]))
        if kind not in action["tags"]:
            action["tags"].append(kind)
        if rel is not None:
            if rel not in action["relations"]:
                action["relations"].append(rel)
            states[rel][k]=aid
        observed.append(dict(event,action=aid,mapped=bool(positions)))
    for action in actions.values():
        tags=set(action["tags"])
        if "E" in tags and "W" in tags:
            action["tags"].remove("W")
            missing["same_action_choose_E"]+=1
        if tags & {"E","W","F-"} and tags & {"P-ret","P-use","F+"}:
            missing["conflicting_same_action"]+=1
            action["tags"]=[]
        action["cost"]=int("W" in action["tags"])
    # A relation receives local credit only with two confirmed actions in order.
    for rel,state in states.items():
        for key,tag in (("ret","P-ret"),("use","P-use")):
            aid=state[key]
            if aid is not None and tag not in actions[aid]["tags"]:
                state[key]=None
                state["interval"]=[0,1]
        ret,use=state["ret"],state["use"]
        if ret is not None and use is not None and actions[ret]["round"]<actions[use]["round"]:
            state["interval"]=[1,1]
    counts=Counter(p for a in actions.values() if a["tags"] for p in a["locations"])
    missing["overlapping_token_positions"]=sum(n>1 for n in counts.values())
    for action in actions.values():
        if any(counts[p]>1 for p in action["locations"]):
            missing["unmapped_action_after_overlap"]+=1
            action["locations"]=[]
    return dict(Y=row["Y"],weights=weights,relations=states,actions=actions,waste_complete=complete,
                missing=dict(missing),events=observed)
