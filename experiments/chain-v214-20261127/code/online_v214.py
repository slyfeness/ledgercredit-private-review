"""Stage 2. Collect Q/V and incremental G, then replay the exact same receipts."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
from time import monotonic
import json

from g_v201 import g_label, reference_value
from ledger_v201 import augment_roles, role_request
from ledger_v21 import finish_pipeline, run_chain
from replay_v212 import digest as payload_digest, rows
from rules_v212 import RuleSet, numeric_reference
from run_v21 import (FIXED_INPUT, Gateway, ReadOnlyR0, call_error, cases_and_roles, digest,
                     g_jobs, judge_request)
from qwen_v201 import transport
from run_v201 import case_conditions, component, dump_rows, read, role_key, role_plan, save, split_groups
from upstream_v214 import expanded_g_pool, merge_linked_roles

STATIC_COUNTS={"R0":45,"T":1078,"D":3048}
RETRYABLE_R0={"json_not_object","output_truncated","role_mapping_invalid"}


def frozen_reply(path,kind,request):
    record=read(path)
    actual=record["attempts"][-1]
    assert record["kind"]==kind and record["error"] is None and call_error(actual) is None,path
    signature=payload_digest(request)
    assert actual["request"]==request and payload_digest(actual["request"])==signature,path
    assert record["attempts"][0]["request"]==request,path
    return actual["parsed"],signature


class Stage2Gateway(Gateway):
    def __init__(self,args,clients,prompts,online):
        super().__init__(args.work,clients,prompts,online)
        self.previous=args.previous
        self.static={}
        self.changed_roles=set()

    def call(self,folder,kind,body,slot,server):
        if kind not in {"T","D"} or folder.parts[:2] in self.changed_roles:
            return super().call(folder,kind,body,slot,server)
        if self.stop.is_set():
            raise RuntimeError("Stage 2 stopped.")
        request=judge_request(self.prompts[kind],body,kind)
        source=folder/f"{slot}.json"
        parsed,signature=frozen_reply(self.previous/"receipts"/source,kind,request)
        with self.lock:
            assert source not in self.static
            self.static[source]=dict(kind=kind,reference=source.as_posix(),request_sha256=signature)
            self.counts[kind].update(logical=1,calls=0,reused=1,unjudged=0,truncated=0,fallbacks=0)
        return parsed


def matching_outputs(args,actual,path):
    dest=args.work/path
    if args.mode=="run":
        save(dest,actual)
    else:
        assert read(dest)==actual,path


def r0_error(context,attempt):
    error=call_error(attempt)
    if error is None and augment_roles(context,attempt["parsed"])["role_fallback"]:
        return "role_mapping_invalid"
    return error


def retry_fallback_roles(args,cases,roster,prompts,gate):
    original={(g,q):dict(question=row["question"],conditions=case_conditions(row,g,q,args.conditions_dir)[0])
              for g,items in split_groups(read(args.input)).items() for q,row in items.items()}
    contexts,mapping=role_plan(original)
    retry=[r for r in roster if r["role_fallback"]]
    assert len(retry)==2 and Counter(r["group"] for r in retry)=={"DSW7":1,"V31":1}
    assert set(r["cache_key"] for r in retry).isdisjoint({r["cache_key"] for r in roster if not r["role_fallback"]})
    gate.counts["R0"]["logical"]-=len(retry)
    gate.counts["R0"]["reused"]-=len(retry)
    framed={scope:merge_linked_roles(case) for scope,case in cases.items()}
    retries=[]
    for index,item in enumerate(retry):
        scope=(item["group"],item["id"])
        question,local_ids=mapping[scope]
        context=contexts[question]
        key=item["cache_key"]
        assert key==role_key(context)
        request=judge_request(prompts["R0"],role_request(context),"R0")
        frozen_reply(args.prior/"r0"/f"{key}.json","R0",request)
        path=args.work/"receipts"/"R0"/f"{key}.json"
        retry_request=request|{"presence_penalty":0.5}
        if not path.exists():
            assert gate.online
            attempts=[gate.clients[index].complete(request)]
            if r0_error(context,attempts[0]) in RETRYABLE_R0:
                attempts.append(gate.clients[index].complete(retry_request))
            save(path,dict(kind="R0",attempts=attempts,error=r0_error(context,attempts[-1]),reused=False))
        receipt=read(path)
        attempts=receipt["attempts"]
        first=r0_error(context,attempts[0])
        error=r0_error(context,attempts[-1])
        assert receipt["kind"]=="R0" and receipt["error"]==error
        assert [r["request"] for r in attempts]==([request,retry_request] if first in RETRYABLE_R0 else [request])
        gate.used.add(path)
        gate.counts["R0"].update(logical=1,calls=len(attempts),unjudged=int(bool(error)),
            fallbacks=int(error in RETRYABLE_R0),truncated=sum(a["finish_reason"]=="length" for a in attempts),
            json_retries=int(first=="json_not_object"),truncation_retries=int(first=="output_truncated"),
            validation_retries=int(first=="role_mapping_invalid"))
        if error and error not in RETRYABLE_R0:
            gate.fail(dict(kind="R0",scope=list(scope),error=error))
        before=framed[scope]
        if error is None:
            result=augment_roles(context,attempts[-1]["parsed"])
            roles={c["id"]:c["role"] for c in result["conditions"]}
            mapped=dict(answer_role=result["answer_role"],linked_roles=result["linked_roles"],
                        condition_roles={cid:roles[shared] for cid,shared in local_ids.items()})
            framed[scope]=merge_linked_roles(augment_roles(cases[scope],mapped))
        after=framed[scope]
        fields=("answer_role","conditions","linked_roles")
        changed=any(before[f]!=after[f] for f in fields)
        if changed:
            gate.changed_roles.add(tuple(component(part) for part in scope))
        retries.append(dict(scope=list(scope),success=error is None,roles_changed=changed,
                            attempts=len(attempts),error=error,cache_key=key,
                            old_roles={f:before[f] for f in fields},new_roles={f:after[f] for f in fields},
                            raw_attempts=attempts if error else [],
                            request_sha256=[payload_digest(a["request"]) for a in attempts]))
    new_roster=[r|{f:framed[r["group"],r["id"]][f] for f in
                   ("answer_role","conditions","linked_roles","role_fallback")} for r in roster]
    return framed,new_roster,retries


def label_stage(args,cases,gate,jobs,gold):
    def source_key(row):
        return tuple(row["scope"]),row["step"],row["fact_id"],row["key"]

    sources={source_key(e):(e,args.previous,"v21.1") for e in rows(args.previous/"G_LABELS.jsonl")}
    assert len(sources)==1094
    extra=[row for row in read(args.extra_g/"G_LABELS.json") if not row["from_frozen"] and row["label"]]
    for row in extra:
        sources.setdefault(source_key(row),(row,args.extra_g,"v21.3"))
    bodies,delivery=g_jobs(cases,gold,jobs)
    labels,ledger,incremental={},[],{}
    reused_signatures={}
    stats=Counter(reused_instances=0,new_instances=0,missing_reference=0,invalid=0,
                  reused_v211_instances=0,reused_v213_instances=0)
    coverage=Counter(row["fact"].get("source") if row["fact"].get("source") in
                     {"未送 Q 的 D 支持","答案句直扫"} else "送进 Q 的新文档" for row in jobs)
    for key,sig in delivery.items():
        cached=sources.get((*key,sig))
        value=None
        original=None
        if sig is None:
            stats["missing_reference"]+=1
        elif cached:
            original_row,origin,original=cached
            token=(origin,sig)
            if token not in reused_signatures:
                request=judge_request(gate.prompts["G"],bodies[sig],"G")
                raw,request_sha=frozen_reply(origin/"receipts"/"G"/f"{sig}.json","G",request)
                reused_signatures[token]=(g_label(raw),request_sha)
            value,_=reused_signatures[token]
            assert value==original_row["label"]
            stats["reused_instances"]+=1
            stats["reused_v211_instances" if original=="v21.1" else "reused_v213_instances"]+=1
        else:
            incremental[sig]=bodies[sig]
            stats["new_instances"]+=1
        labels[key]=value
        ledger.append((key,sig,original))

    def one(entry):
        i,(sig,body)=entry
        result=gate.call(Path("G"),"G",body,sig,i%4)
        return sig,g_label(result)

    with ThreadPoolExecutor(max_workers=24 if args.mode=="run" else 3) as pool:
        collected=dict(pool.map(one,enumerate(incremental.items())))
    gate.check_fallback_budget(("G",),final=True)
    records=[]
    for key,sig,reused in ledger:
        if not reused and sig is not None:
            labels[key]=collected[sig]
        value=labels[key]
        stats["invalid"]+=int(sig is not None and value is None)
        records.append(dict(scope=list(key[0]),step=key[1],fact_id=key[2],key=sig,from_frozen=bool(reused),
                            source=reused or "v21.4",label=value))
    matching_outputs(args,records,Path("G_LABELS.json"))
    stats.update(instances=len(records),new_requests=len(incremental),reused_requests=len(reused_signatures))
    summary=dict(stats)
    summary["coverage"]=dict(coverage)
    summary["labels"]=dict(Counter(value["answer_relation"] for value in labels.values() if value))
    return {key:value["answer_relation"] if value else None for key,value in labels.items()},summary


def smoke_schema(kind,result):
    if kind=="Q":
        return ({"discussed","assumptions","bet"} <= result.keys() and
                isinstance(result["discussed"],list) and isinstance(result["assumptions"],list)
                and (result["bet"] is None or isinstance(result["bet"],str)))
    required={"actually_rejected","verdict","criterion","condition_id","condition_quote","in_question"}
    return (required <= result.keys() and type(result["actually_rejected"]) is bool
            and result["verdict"] in ("成立","不成立","说不清")
            and isinstance(result["criterion"],str) and bool(result["criterion"].strip())
            and all(result[k] is None or isinstance(result[k],str) for k in ("condition_id","condition_quote"))
            and type(result["in_question"]) is bool)


def smoke(args,prompts):
    svc=read(args.service)
    assert svc["context"]==32768 and svc["replicas"]==4
    clients=[transport(e) for e in svc["endpoints"]]
    conditions=[dict(id="c1",text="Workshop opening year",role="workshop"),
                dict(id="A",text="Workshop name",role="workshop")]
    q=dict(conditions=conditions,ledger={"premises":[]},current_step={"queries":["workshop records"]},
           thinking=[dict(id="N1",text="Nera Workshop opened in 1998 and fits the requirement.")],
           submitted=[],evidence=[dict(id="E1",object="Nera Workshop",role="workshop",
                                      quote="Nera Workshop opened in 1998.",old=False)])
    v=dict(conditions=conditions,object="Nera Workshop",reason="Wrong opening year",
           context=[dict(id="N1",text="I rule out Nera Workshop because it opened in 1980.")],facts=[])
    q_conflict=q|dict(thinking=[dict(id="N1",text="It opened in the wrong year, but I still adopt Nera Workshop.")])
    v_implicit=v|dict(context=[dict(id="N1",text="The workshop opened in 1980, outside the required year.")])
    cases=[("Q",q,0),("V",v,1),("Q",q_conflict,2),("V",v_implicit,3),("Q",q,0)]

    def one(c):
        kind,body,replica=c
        response=clients[replica].complete(judge_request(prompts[kind],body,kind))
        passed=call_error(response) is None and smoke_schema(kind,response["parsed"])
        return dict(kind=kind,replica=replica,passed=passed,attempt=response)

    with ThreadPoolExecutor(max_workers=5) as pool:
        checks=list(pool.map(one,cases))
    passed=sum(r["passed"] for r in checks)
    save(args.smoke,dict(passed=passed,expected=5,cases=checks))
    assert passed==5
    print("Q/V no-thinking startup smoke 5/5.",flush=True)


def run(args,prompts):
    online=args.mode=="run"
    if online:
        service=read(args.service)
        assert (service["model"],service["tp"],service["replicas"],service["context"],service["precision"])==(
            "Qwen3.5-27B",1,4,32768,"BF16")
        assert read(args.smoke)["passed"]==5
        clients=[transport(u) for u in service["endpoints"]]
    else:
        clients=[ReadOnlyR0()]*4
    gate=Stage2Gateway(args,clients,prompts,online)
    with ExitStack() as stack:
        docs=[stack.enter_context(ThreadPoolExecutor(max_workers=10 if online else 3)) for _ in clients]
        args.workers=[stack.enter_context(ThreadPoolExecutor(max_workers=6 if online else 2)) for _ in clients]
        cases,roles=cases_and_roles(args,prompts,gate)
        assert roles==read(args.previous/"R0_ROSTER.json")
        cases,roles,retries=retry_fallback_roles(args,cases,roles,prompts,gate)
        matching_outputs(args,roles,Path("R0_ROSTER.json"))
        matching_outputs(args,retries,Path("R0_RETRIES.json"))
        scopes=[(g,q,v) for g,q in cases for v in "ab"]
        order=sorted(cases,key=lambda k:len(cases[k]["steps"]),reverse=True)

        def chain(scope,server):
            group,item,mode=scope
            folder=Path(*(component(k) for k in scope))

            def judge(kind,prompt,body,slot):
                assert prompt==prompts[kind]
                return gate.call(folder,kind,body,slot,server)

            info=run_chain(cases[group,item],judge,prompts,pool=docs[server],
                           rules=RuleSet(revised=True,behavioral=True,structural=True))
            gate.done(group)
            return scope,info

        pending=[args.workers[i%4].submit(chain,(g,q,v),i%4)
                 for i,(g,q) in enumerate(order) for v in "ab"]
        finished=dict(task.result() for task in as_completed(pending))
    assert set(finished)==set(scopes) and sum(map(len,finished.values()))==1126
    assert all(gate.counts[k]["logical"]==n and
               gate.counts[k]["calls"]>=n-gate.counts[k]["reused"] for k,n in STATIC_COUNTS.items())
    assert gate.counts["R0"]["reused"]==43 and 2<=gate.counts["R0"]["calls"]<=4
    assert len(gate.static)==sum(gate.counts[k]["reused"] for k in ("T","D"))
    assert all(r["reference"] for r in gate.static.values())
    assert gate.counts["Q"]["logical"]==1046
    gate.check_fallback_budget(("T","D","Q","V"),final=True)
    matching_outputs(args,[gate.static[key] for key in sorted(gate.static)],Path("STATIC_REUSE.json"))
    built={scope:finished[scope] for scope in scopes}
    if online:
        save(args.work/"CHAINS_DONE.json",dict(chains=100,steps=1126))
        print("All 100 chains sealed. Matching frozen G and labeling new facts.",flush=True)
    gold=read(args.gold)
    reference={scope:reference_value(gold.get(scope[0],{}).get(scope[1])) for scope in scopes}
    policies={scope:RuleSet(revised=True,behavioral=True,structural=True,
                           numeric_answer=numeric_reference(reference[scope])) for scope in scopes}
    extra_pool={scope:expanded_g_pool(cases[scope[:2]],reference[scope],built[scope]) for scope in scopes}
    g_status=None
    final_labels={}

    def label(jobs):
        nonlocal g_status,final_labels
        final_labels,g_status=label_stage(args,cases,gate,jobs,gold)
        return final_labels

    v1=finish_pipeline(built,label,rules=policies,extra_g=extra_pool)
    for (group,item,mode),result in v1.items():
        f=args.work/"V1"/"results"/component(group)/component(item)/f"{mode}.jsonl"
        if online:
            dump_rows(f,result)
        else:
            assert result==rows(f),f
    assert gate.used==set((args.work/"receipts").rglob("*.json"))
    outcomes={key:dict(value) for key,value in gate.counts.items()}
    outcomes["G"]["logical"]=outcomes["G"].get("logical",0)+g_status["reused_requests"]
    outcomes["G"]["reused"]=g_status["reused_requests"]
    summary=dict(chains=100,steps=1126,g=g_status,counts=outcomes,fallbacks=gate.sorted_fallbacks(),
                 exact_trajectories=48,role_changes=len(gate.changed_roles),
                 input_sha256=digest(args.input),service_sha256=digest(args.service))
    if online:
        save(args.work/"ONLINE_SUMMARY.json",summary|{"seconds":round(monotonic()-gate.begin,2)})
        print("Online V1 sealed. Starting exact CPU replay.",flush=True)
    else:
        assert summary=={k:v for k,v in read(args.work/"ONLINE_SUMMARY.json").items() if k!="seconds"}
        more={scope:replace(rule,repeat_window=True) for scope,rule in policies.items()}
        v3=finish_pipeline(built,lambda _:final_labels,rules=more,extra_g=extra_pool)
        for (group,item,mode),result in v3.items():
            path=args.work/"V3"/"results"/component(group)/component(item)/f"{mode}.jsonl"
            dump_rows(path,result)
        save(args.work/"ONLINE_REPLAY.json",dict(chains=100,steps=1126,inconsistencies=0,
             derived_v3=100,static_request_hash_checks=len(gate.static)+43,baseline_r0_requests_verified=45))
        print("Exact CPU replay 0 inconsistencies. Online V3 derived from the same receipts.",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("smoke","run","replay"),required=True)
    for name in ("input","conditions-dir","reference","prior","previous","extra-g","gold","work","service","smoke"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    assert digest(args.input)==FIXED_INPUT
    seal=read(args.previous/"REPLAY.json")
    assert (seal["chains"],seal["steps"],seal["inconsistencies"])==(100,1126,0)
    paths={k:args.reference/(f"prompt_v214_{k}.txt" if k in ("Q","V") else f"prompt_v21_{k}.txt")
           for k in seal["prompt_sha256"]}
    assert all(digest(paths[k])==seal["prompt_sha256"][k] for k in ("R0","T","D","G"))
    prompts={k:path.read_text(encoding="utf8") for k,path in paths.items()}
    smoke(args,prompts) if args.mode=="smoke" else run(args,prompts)
