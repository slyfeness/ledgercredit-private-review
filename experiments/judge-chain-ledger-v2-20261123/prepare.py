"""Freeze the shared observation packet and audit the two authorized native traces."""
import hashlib
import json
from pathlib import Path
import re
import sys

from ledger_grpo.ledgercredit.ledger import repeat_flags
from ledger_grpo.ledgercredit.stages import search_records

SELECTED={"170":("e9e2bcdb506f93d5df1720723d0800bc121d75c953e7651629d661995a18dd63",7),
          "528":("85f84fc48ac2c5056afdb7e2a2bc3a930b365252544501ffd159ff1337b5962b",10)}
SPLIT_SHA="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
GOLD_SHA="c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"


def sha(s):
    return hashlib.sha256(s.encode("utf-8") if isinstance(s,str) else s).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def arguments(value):
    return json.loads(value) if isinstance(value,str) else value


def peek_gold(text, qid):
    string=rb'"(?:[^"\\]|\\.)*"'
    result=re.search(rb'(?<!\\)"'+qid.encode()+rb'"\s*:\s*('+string+rb'|\[\s*(?:'+string+rb'\s*,\s*)*'+string+rb'\s*\])',
                     text.split(b'"provenance"',1)[0])
    need(result is not None,"selected gold guard row missing")
    decoded=json.loads(result[1])
    return [decoded] if isinstance(decoded,str) else decoded


def make(output,source,adoption,frozen,split,gold):
    raw_split=split.read_bytes()
    obj=json.loads(raw_split)
    train,test=(set(map(str,obj[k])) for k in ("train","test"))
    need(sha(raw_split)==SPLIT_SHA and len(test)==166 and not test&train
         and set(SELECTED)<=train and not set(SELECTED)&test,"frozen split guard")
    raw_gold=gold.read_bytes()
    need(sha(raw_gold)==GOLD_SHA,"gold guard digest")
    need(read(adoption/"outputs/fingerprints.json")==read(frozen/"fingerprints.json"),"v6.1 source fingerprint")
    records=read(frozen/"records.json")
    tracks=read(adoption/"prepared.json")
    support_rows={r["query_id"]:r for ln in (adoption/"outputs/support_events.jsonl").read_bytes().splitlines()
                  if (r:=json.loads(ln))["query_id"] in SELECTED}
    all_audits,prepared=[],[]
    for qid,(source_hash,expected_count) in SELECTED.items():
        tid=qid+"__rep1"
        directory=source/"trajectories"/tid
        raw=(directory/"trajectory.json").read_bytes()
        terminal=read(directory/"TERMINAL.json")
        need(terminal["run_id"]==tid and sha(raw)==source_hash==terminal["trajectory"]["sha256"],"native SHA mismatch")
        native=json.loads(raw)
        track=tracks[qid]
        proof_path=adoption/"support"/(qid+".json")
        proof=read(proof_path)
        need(track["sha256"]==source_hash==proof["source_sha256"] and track["trajectory_id"]==proof["trajectory_id"]==tid,
             "adoption trace binding")
        need(support_rows[qid]=={k:v for k,v in proof.items() if k!="attempts"},"support receipt disagreement")
        support={}
        for e in proof["events"]:
            support.setdefault(e["stage_t"],[]).append(e["claim_id"])
        need(support==({"170":{5:["k1","k2"]},"528":{2:["k1","k2","k3"],5:["k5"]}}[qid]),
             "unexpected frozen support event set")
        question=next(m["content"] for m in native["rounds"][0]["actor_visible_messages"] if m["role"]=="user")
        need(sha(question)==terminal["question_sha256"],"question SHA mismatch")
        refs=peek_gold(raw_gold,qid)
        assertions=[]
        masked=0
        for condition in records[qid]["conditions"]:
            text=condition["claim"]
            for ref in sorted(set(refs),key=len,reverse=True):
                if ref.strip():
                    text,n=re.subn(r"(?<!\w)"+re.escape(ref)+r"(?!\w)","[参考答案已遮蔽]",text,flags=re.I)
                    masked+=n
            assertions.append({"id":condition["id"],"text":text})
        rows=native["rounds"]
        rounds={r["round_id"]:r for r in rows}
        need(terminal["status"]=="MODEL_FINAL_STOP" and len(rows)==expected_count+1,"final boundary")
        final=rows[-1]["content"]
        need(final==track["behavior"]["final"]["text"],"formal submission provenance")
        behavior={r["stage"]:r for r in track["behavior"]["rounds"]}
        events=sorted(native["tool_events"],key=lambda x:(x["round_id"],x["dispatch_order"]))
        stage_events={(s["unit_id"],e["event_id"]):e for s in track["stages"] for e in s["tool_events"]}
        need(len(events)==expected_count,"native search count")
        seen={}
        history=[]
        steps=[]
        for step,event in enumerate(events,1):
            rid=event["round_id"]
            unit=rid
            frozen_event=stage_events.get((unit,event["event_id"]))
            next_round=rounds[rid+1]
            actor=rounds[rid]
            query=arguments(event["exact_arguments"])["query"]
            raw_tool=next((c for c in actor["raw_response"]["choices"][0]["message"].get("tool_calls") or []
                           if c["id"]==event["tool_call_id"]),None)
            observed=search_records(json.loads(event["exact_result"]))
            documents=[]
            repeated_checks=[]
            lengths=[]
            docids=[]
            for rank,item in enumerate(observed,1):
                did=str(item["docid"])
                snippet=item["snippet"]
                docids.append(did)
                earlier=seen.get(did,[])
                title=re.match(r"\A(?:---\r?\n)?title:[ \t]*(.+?)(?:\r?\n|$)",snippet,re.I)
                before=[old_step for old_step,_ in earlier]
                if before:
                    doc={"docid":did,"title":title[1] if title else None,"previous_seen_stages":before}
                    repeated_checks.append({"docid":did,"previous_seen_stages":before,
                       "matches_every_previous_snippet":all(text==snippet for _,text in earlier),
                       "different_from_stages":[old for old,text in earlier if text!=snippet]})
                else:
                    doc={"docid":did,"title":title[1] if title else None,"snippet":snippet}
                documents.append(doc)
                lengths.append({"rank":rank,"docid":did,"snippet_chars":len(snippet)})
            strict=None
            canonical_docids=None
            if frozen_event:
                canonical_docids=[str(r["docid"]) for r in frozen_event["returned_docids"]]
                strict=bool(repeat_flags(frozen_event,history,set(seen))[1]) if frozen_event["fed_to_model"] else False
                if frozen_event["fed_to_model"] and frozen_event["status"]=="ok":
                    history.append(frozen_event)
            news=sum("snippet" in doc for doc in documents)
            olds=len(documents)-news
            old_thought=actor.get("reasoning_content") or ""
            new_thought=next_round.get("reasoning_content") or ""
            native_ids=event.get("retrieved_docids")
            if native_ids and isinstance(native_ids[0],dict):
                native_ids=[str(x["docid"]) for x in native_ids]
            elif native_ids is not None:
                native_ids=list(map(str,native_ids))
            else:
                native_ids=canonical_docids
            audit={"trajectory_id":tid,"stage":step,"actor_round":rid,"frozen_v6_1_unit":unit,
                   "before_equals_round_reasoning":old_thought==(actor.get("reasoning_content") or ""),
                   "after_equals_next_reasoning":new_thought==(next_round.get("reasoning_content") or ""),
                   "before_matches_frozen_behavior":old_thought==behavior.get(rid,{}).get("thinking"),
                   "after_matches_frozen_behavior":new_thought==behavior.get(rid+1,{}).get("thinking"),
                   "query_equals_actual_call_parameter":bool(raw_tool and query==arguments(raw_tool["function"]["arguments"]).get("query")),
                   "docids_equal_retrieved_docids":docids==native_ids,"returned_docids":docids,
                   "retrieved_docids_source":"native event" if event.get("retrieved_docids") is not None else "frozen adoption Stage returned_docids",
                   "retrieved_docids":native_ids,"repeated_docid_checks":repeated_checks,"new_documents":news,"old_documents":olds,
                   "strict_repeat_I_N":strict,"first_supported":support.get(unit,[]),
                   "support_events_at_zero_new_docs":support.get(unit,[]) if news==0 else [],"snippet_lengths":lengths,
                   "before_sha256":sha(old_thought),"next_sha256":sha(new_thought)}
            all_audits.append(audit)
            facts={"stage":step,"actor_round":rid,"frozen_v6_1_unit":unit,"query":query,"returned":documents,
                   "new_documents":news,"old_documents":olds,"first_supported":support.get(unit,[]),"strict_repeat_I_N":strict}
            row={"facts":facts,"thinking_before":old_thought,"next_thinking":new_thought}
            if step==expected_count:
                row["formal_answer"]=final
            steps.append(row)
            for item in observed:
                seen.setdefault(str(item["docid"]),[]).append((step,item["snippet"]))
        prepared.append({"trajectory_id":tid,"question":question,"assertions":assertions,"steps":steps,
                         "formal_answer":final,"metadata":{"source_sha256":source_hash,"support_sha256":sha(proof_path.read_bytes()),
                                                           "masked_reference_mentions_in_table":masked,"split_sha256":SPLIT_SHA}})
    output.mkdir(mode=0o700)
    (output/"INPUT.json").write_text(json.dumps(prepared,ensure_ascii=False)+"\n",encoding="utf-8")
    with (output/"AUDIT.jsonl").open("w",encoding="utf-8") as f:
        for audit in all_audits:
            f.write(json.dumps(audit,ensure_ascii=False)+"\n")
    print(json.dumps({"selected":[d["trajectory_id"] for d in prepared],"stages":len(all_audits),
        "zero_new_support":[[r["trajectory_id"],r["stage"],r["support_events_at_zero_new_docs"]]
                            for r in all_audits if r["support_events_at_zero_new_docs"]],
        "mismatches":{k:sum(not r[k] for r in all_audits) for k in ("before_equals_round_reasoning","after_equals_next_reasoning",
                         "before_matches_frozen_behavior","after_matches_frozen_behavior","query_equals_actual_call_parameter","docids_equal_retrieved_docids")},
        "changed_old_snippets":sum(not q["matches_every_previous_snippet"] for r in all_audits for q in r["repeated_docid_checks"]),
        "prepared_sha256":sha((output/"INPUT.json").read_bytes()),"audit_sha256":sha((output/"AUDIT.jsonl").read_bytes())}),flush=True)


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))

