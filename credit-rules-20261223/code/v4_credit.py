"""V4 rule interface shared by offline replay and the actor's existing audit."""
from collections import defaultdict
import math
import os
from pathlib import Path

from credit_facts import lines
from v4_amounts import allocate
from v4_file_labels import file_labels
from v4_text import contiguous, text_labels

def settings():
    if os.getenv("V4_BRANCH","0").lower() not in ("0","false","no","off"):
        raise NotImplementedError("V4 branch sampling is not implemented")
    label=os.getenv("V4_LABELS","text")
    waste=os.getenv("V4_WASTE","repeat")
    submit=os.getenv("V4_SUBMIT","split")
    scale=os.getenv("V4_SCALE","raw")
    if waste not in ("repeat","stall","judge") or submit not in ("split","full") or scale not in ("raw","grpo"):
        raise ValueError("Invalid V4 credit options")
    return label,waste,submit,scale

def import_records(source):
    records={}
    for row in lines(Path(source)):
        rid=row["rid"]
        if rid in records:
            raise ValueError(("Duplicate M3 record",rid))
        records[rid]=row
    return records

def process(items,messages_by_rid,ids,baseline,decoder,catalog,settings_value=None,records=None):
    label,waste,submit,scale=settings_value or settings()
    if label!="text" and records is None:
        records=import_records(label)
    if decoder is None or len(ids)!=len(items) or len(baseline)!=len(items):
        raise ValueError("V4 requires the original sampled response IDs and a tokenizer for each row")
    groups=defaultdict(list)
    for i,row in enumerate(items):
        groups[row["uid"]].append(i)
    results=[None]*len(items)
    for group in groups.values():
        if len(group)!=8 or len({items[i]["qid"] for i in group})!=1:
            raise ValueError("V4 requires eight trajectories per question group")
        members=[]
        for i in group:
            row=items[i]
            rid=row["rid"]
            if label=="text":
                member=text_labels(row,messages_by_rid[rid],ids[i],decoder,catalog,waste)
            else:
                if rid not in records:
                    raise ValueError(("Missing M3 record",rid))
                member=file_labels(row,ids[i],decoder,catalog,records[rid])
            members.append(member)
        paid=allocate(members,submit)
        for i,member,pay in zip(group,members,paid,strict=True):
            row=items[i]
            rounds=[dict(stage,segments=[]) for stage in row["rounds"]]
            generated=sum(stage["n"] for stage in rounds)
            actions={}
            owner=set()
            for key,action in member["actions"].items():
                stage=rounds[action["round"]-1]
                amount=pay["amounts"][key]["total"]
                locations=action["locations"]
                spans=contiguous(locations)
                for start,n in spans:
                    if start<stage["offset"] or start+n>stage["offset"]+stage["n"]:
                        raise ValueError(("V4 action outside generation",row["rid"],key))
                if owner.intersection(locations) or len(set(locations))!=len(locations):
                    raise ValueError(("V4 action overlap",row["rid"],key))
                owner.update(locations)
                if locations and amount:
                    token=generated*amount/len(locations)
                    stage["segments"].extend({"start":start,"n":n,"A":token,"action":key} for start,n in spans)
                actions[key]={k:v for k,v in action.items() if k!="locations"}
                actions[key].update(mapped_tokens=len(locations),spans=spans,**pay["amounts"][key],
                                    unallocated=amount if not locations else 0.)
            for stage in rounds:
                stage["segments"].sort(key=lambda x:x["start"])
            results[i]=dict(row,rounds=rounds,v4={"actions":actions,"relations":member["relations"],
                        "weights":member["weights"],"missing":member["missing"],
                        **{k:v for k,v in pay.items() if k!="amounts"}})
            if "events" in member:
                results[i]["v4"]["events"]=member["events"]
    denominator=math.fsum(sum(p["n"]*p["A"]**2 for s in r["rounds"] for p in s["segments"]) /
                          sum(s["n"] for s in r["rounds"]) for r in results)/len(results)
    numerator=math.fsum(a*a for a in baseline)/len(results)
    if scale=="grpo":
        if denominator==0 and numerator!=0:
            raise ValueError("Cannot match nonzero GRPO RMS with zero V4 credit")
        rho=math.sqrt(numerator/denominator) if denominator else 0.
    else:
        rho=1.
    for row in results:
        for stage in row["rounds"]:
            for segment in stage["segments"]:
                segment["A"]*=rho
                if not math.isfinite(segment["A"]):
                    raise ValueError("Nonfinite V4 credit")
    return results,rho,dict(rule="v4",labels=label,waste=waste,submit=submit,scale=scale,grpo_rms=math.sqrt(numerator),
                            raw_v4_rms=math.sqrt(denominator),rms=rho*math.sqrt(denominator),rho=rho)

def online(batch,items,baseline,tokenizer,step,catalog):
    mask=batch.batch["response_mask"]
    responses=batch.batch["responses"]
    if responses.shape!=mask.shape:
        raise ValueError("V4 requires aligned actor responses and response_mask")
    meta=batch.non_tensor_batch
    messages={row["rid"]:entry["messages"] for row,entry in zip(items,meta["messages"],strict=True)}
    max_ends=[max(s["offset"]+s["n"] for s in row["rounds"]) for row in items]
    ids=[responses[i,:end].tolist() for i,end in enumerate(max_ends)]
    results,rho,info=process(items,messages,ids,baseline,tokenizer,catalog)
    info["step"]=step
    return results,rho,info
