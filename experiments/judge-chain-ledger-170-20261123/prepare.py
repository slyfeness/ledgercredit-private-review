"""Materialize only training trajectory 170 with sealed support metadata."""
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

from ledger_grpo.ledgercredit.ledger import repeat_flags
from ledger_grpo.ledgercredit.stages import search_records

TID="170__rep1"
QID="170"
TRACE_SHA="e9e2bcdb506f93d5df1720723d0800bc121d75c953e7651629d661995a18dd63"
SPLIT_SHA="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
GOLD_SHA="c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def need(value, message):
    if not value:
        raise ValueError(message)


def prepare(out, natural, adoption, fixed, split, gold):
    raw_split=split.read_bytes()
    sets=json.loads(raw_split)
    train,test=(set(map(str,sets[key])) for key in ("train","test"))
    need(digest(raw_split)==SPLIT_SHA and len(test)==166 and not train & test
         and QID in train and QID not in test,"frozen training scope")
    folder=natural/"trajectories"/TID
    raw=(folder/"trajectory.json").read_bytes()
    terminal=read(folder/"TERMINAL.json")
    need(digest(raw)==TRACE_SHA==terminal["trajectory"]["sha256"] and terminal["run_id"]==TID,"trajectory identity")
    native=json.loads(raw)
    proof=read(adoption/"support/170.json")
    summaries=[r for line in (adoption/"outputs/support_events.jsonl").read_bytes().splitlines()
               if (r:=json.loads(line))["trajectory_id"]==TID]
    need(len(summaries)==1 and proof["trajectory_id"]==TID and proof["source_sha256"]==TRACE_SHA,"frozen support receipt")
    need(summaries[0]=={k:v for k,v in proof.items() if k!="attempts"},"duplicate support receipt mismatch")
    events={x["claim_id"]:x["stage_t"] for x in proof["events"]}
    need(events=={"k1":5,"k2":5},"unexpected frozen support map")
    need(read(adoption/"outputs/fingerprints.json")==read(fixed/"fingerprints.json"),"v6.1 lineage")
    records=read(fixed/"records.json")
    claims=records[QID]["conditions"]
    need([r["id"] for r in claims]==["k1","k2","k3","k4"],"unexpected frozen claim inventory")

    # Gold is used only to catch accidental privileged answer text in the table.
    # It is never added to the prepared payload or to a Judge request.
    raw_gold=gold.read_bytes()
    need(digest(raw_gold)==GOLD_SHA,"gold source digest")
    string=rb'"(?:[^"\\]|\\.)*"'
    m=re.search(rb'(?<!\\)"170"\s*:\s*('+string+rb'|\[\s*(?:'+string+rb'\s*,\s*)*'+string+rb'\s*\])',
                raw_gold.split(b'"provenance"',1)[0])
    need(m is not None,"gold audit row missing")
    known=json.loads(m[1])
    known=[known] if isinstance(known,str) else known
    table=[]
    masked=0
    for c in claims:
        text=c["claim"]
        for answer in sorted(set(known),key=len,reverse=True):
            if answer.strip():
                text,n=re.subn(r"(?<!\w)"+re.escape(answer)+r"(?!\w)","[参考答案已遮蔽]",text,flags=re.I)
                masked+=n
        table.append({"id":c["id"],"text":text})

    track=read(adoption/"prepared.json")[QID]
    need(track["trajectory_id"]==TID and track["sha256"]==TRACE_SHA,"adoption stage lineage")
    rounds=native["rounds"]
    need(all(r["response_received"] for r in rounds),"unserved native round")
    final=rounds[-1]
    need(terminal["status"]=="MODEL_FINAL_STOP" and bool(final["content"])
         and track["behavior"]["final"]["text"]==final["content"],"formal submission identity")
    question=next(x["content"] for x in rounds[0]["actor_visible_messages"] if x["role"]=="user")
    need(digest(question.encode())==terminal["question_sha256"],"question digest")
    by_round={r["round_id"]:r for r in rounds}
    events_native=native["tool_events"]
    need(len(events_native)==terminal["search_calls"]==7,"search inventory")
    stage_events=[(s["unit_id"],e) for s in track["stages"] for e in s["tool_events"]]
    need(len(stage_events)==len(events_native),"adoption vs natural event count")
    seen_docs={}
    repeat_history=[]
    details=[]
    for idx,((unit,canonical),event) in enumerate(zip(stage_events,events_native,strict=True),1):
        need(unit==idx==event["round_id"] and event["event_id"]==canonical["event_id"],
             "stage and actor-round mapping")
        need(canonical["fed_to_model"] and canonical["status"]=="ok","invalid frozen visible search")
        need(canonical["return_text"]==event["exact_result"],"tool response lineage")
        args=event["exact_arguments"]
        args=json.loads(args) if isinstance(args,str) else args
        hits=search_records(json.loads(event["exact_result"]))[:5]
        need(len(hits)==5,"frozen top-five inventory")
        docs=[]
        for rank,hit in enumerate(hits,1):
            docid=str(hit["docid"])
            snippet=hit["snippet"]
            title=hit.get("title")
            if not title:
                tagged=re.match(r"^Title:[ \t]*(.+?)(?:\r?\n|$)",snippet,re.I)
                title=tagged[1] if tagged else None
            earlier=seen_docs.get(docid,[])
            docs.append(dict(rank=rank,docid=docid,title=title,body_first_800=snippet[:800],
                             first_appearance=not earlier,previous_seen_stages=list(earlier)))
        _,strict=repeat_flags(canonical,repeat_history,set(seen_docs))
        repeat_history.append(canonical)
        for docid in {row["docid"] for row in docs}:
            seen_docs.setdefault(docid,[]).append(idx)
        facts=dict(stage=idx,actor_round=event["round_id"],frozen_v6_1_unit=unit,query=args["query"],returned=docs,
                   new_documents=sum(r["first_appearance"] for r in docs),
                   old_documents=sum(not r["first_appearance"] for r in docs),
                   first_supported=[k for k,s in events.items() if s==unit],strict_repeat_I_N=strict)
        nxt=by_round[unit+1]
        detail=dict(facts=facts,thinking_before=by_round[unit].get("reasoning_content") or "",
                    next_thinking=nxt.get("reasoning_content") or "")
        if nxt["round_id"]==final["round_id"]:
            detail["formal_answer"]=final["content"]
        details.append(detail)
    need(len(details)==7 and final["round_id"]==8,"final boundary")
    data=dict(trajectory_id=TID,question=question,assertions=table,steps=details,formal_answer=final["content"],
              metadata={"trajectory_sha256":TRACE_SHA,"split_sha256":SPLIT_SHA,"support_sha256":digest((adoption/"support/170.json").read_bytes()),
                        "assertion_table_sha256":digest(json.dumps(claims,ensure_ascii=False,sort_keys=True).encode()),
                        "masked_reference_occurrences":masked,
                        "missing_titles":sum(d["title"] is None for s in details for d in s["facts"]["returned"])})
    with out.open("x",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False)
        f.write("\n")
    print(json.dumps({"trajectory_id":TID,"frozen_partition":"train","heldout_count":166,"steps":len(details),
                      "final_round":8,"first_support":events,"missing_titles":data["metadata"]["missing_titles"],
                      "masked_reference_occurrences":masked}),flush=True)


if __name__=="__main__":
    prepare(*(Path(a) for a in sys.argv[1:]))

