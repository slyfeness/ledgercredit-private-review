"""Run sealed M2 chains from validated sources or previously recorded Judge calls."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from threading import Lock
from time import monotonic
import json
import re

from g_v201 import g_label, reference_value
from ledger_v201 import augment_roles, norm, role_request
from ledger_v21 import finish_pipeline, run_chain
from online_v214 import smoke_schema
from qwen_v201 import transport
from replay_v212 import rows
from rules_v212 import RuleSet, numeric_reference
from run_v21 import Gateway, RETRYABLE, ReadOnlyR0, call_error, g_jobs, judge_request
from run_v201 import component, dump_rows, read, save, split_groups, validate_case
from upstream_v214 import expanded_g_pool, merge_linked_roles

ROOT=Path(__file__).resolve().parent.parent
FILES={"Q0":"prompt_m2_Q0.txt", **{k:f"prompt_v21_{k}.txt" for k in ("R0","T","D","G")},
       **{k:f"prompt_v214_{k}.txt" for k in ("Q","V")}}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def prompts():
    md=(ROOT/"reference"/"M2_FREEZE_RECORD.md").read_text(encoding="utf8")
    expected={}
    for line in md.splitlines():
        if line.startswith("| `") and (sig:=re.search(r"[0-9a-f]{64}",line)):
            expected[line.split("|")[1].strip().strip("`")]=sig[0]
    assert set(expected)==set(FILES)
    paths={k:ROOT/"reference"/name for k,name in FILES.items()}
    assert all(digest(path)==expected[k] for k,path in paths.items())
    return {k:p.read_text(encoding="utf8") for k,p in paths.items()}


def q0_conditions(raw):
    data=(raw or {}).get("conditions")
    if not isinstance(data,list) or not 1<=len(data)<=11:
        return None
    if not all(isinstance(r,dict) and isinstance(r.get("id"),str) and
               isinstance(r.get("text"),str) and r["text"].strip() for r in data):
        return None
    ids=[r["id"] for r in data]
    if ids!=[*(f"c{i}" for i in range(1,len(data))),"A"]:
        return None
    return [{"id":r["id"],"text":r["text"]} for r in data]


def parse_kind(kind, raw, body):
    if kind=="Q0":
        return q0_conditions(raw)
    if kind=="R0":
        mapped=merge_linked_roles(augment_roles(body,raw))
        return None if mapped["role_fallback"] else mapped
    if kind=="G":
        return g_label(raw)


class M2Gateway(Gateway):
    def __init__(self, root, clients, frozen, online):
        super().__init__(root,clients,frozen,online)
        self.counts["Q0"]=Counter()
        self.logical_by_scope=defaultdict(Counter)

    def check_fallback_budget(self,kinds,*,final=False):
        for kind,stat in [*((k,self.counts[k]) for k in kinds),
                          ("all",Counter(logical=sum(x["logical"] for x in self.counts.values()),
                                         fallbacks=sum(x["fallbacks"] for x in self.counts.values())))]:
            if stat["fallbacks"] and stat["fallbacks"]*200>stat["logical"]:
                self.fail(dict(kind=kind,error="fallback rate exceeds 0.5%",**dict(stat)))

    def validated(self, folder, kind, body, slot, server):
        assert kind in {"Q0","R0","G"}
        request=judge_request(self.prompts[kind],body,kind)
        path=self.root/"receipts"/folder/f"{slot}.json"
        retry=request|{"presence_penalty":0.5} if kind in ("Q0","R0") else request

        def error(attempt):
            return call_error(attempt) or (None if parse_kind(kind,attempt["parsed"],body) is not None else "schema_invalid")

        allowed=RETRYABLE|{"schema_invalid"}
        if self.stop.is_set():
            raise RuntimeError("The Judge run has stopped.")
        if not path.is_file():
            assert self.online
            attempts=[self.clients[server].complete(request)]
            if error(attempts[0]) in allowed:
                attempts.append(self.clients[server].complete(retry))
            save(path,dict(kind=kind,attempts=attempts,error=error(attempts[-1])))
        record=read(path)
        attempts=record["attempts"]
        first,last=error(attempts[0]),error(attempts[-1])
        assert record["kind"]==kind and record["error"]==last
        assert [a["request"] for a in attempts]==([request,retry] if first in allowed else [request])
        with self.lock:
            self.used.add(path)
            self.counts[kind].update(logical=1,calls=len(attempts),unjudged=int(last is not None),
                fallbacks=int(last in allowed),truncated=sum(a["finish_reason"]=="length" for a in attempts),
                retries=len(attempts)-1,json_retries=int(first=="json_not_object"),
                validation_retries=int(first=="schema_invalid"),truncation_retries=int(first=="output_truncated"))
            if last and last not in allowed:
                self.fail(dict(kind=kind,scope=folder.as_posix(),slot=slot,error=last))
            self.check_fallback_budget((kind,))
            if self.online and len(self.used)%25==0:
                save(self.root/"PROGRESS.json",self.state())
        return (None if last else parse_kind(kind,attempts[-1]["parsed"],body)),attempts[-1]["parsed"],len(attempts)


class FrozenDevelopment:
    def __init__(self, source, static, labels, phase):
        self.source,self.static,self.labels,self.phase=source,static,labels,phase
        self.changed=Counter()
        self.used=Counter()
        self.lock=Lock()

    def bind(self,scope,prompts):
        folder=Path(*(component(p) for p in scope))

        def judge(kind,prompt,body,slot):
            assert prompt==prompts[kind]
            stat=kind in ("T","D")
            path=(self.static if stat else self.source)/"receipts"/folder/f"{slot}.json"
            if kind=="V":
                prefix=path.parent
                # Removing a rejection can shift later V ordinals without changing their inputs.
                request=judge_request(prompt,body,kind)
                possible=[p for p in sorted(prefix.glob("V*.json"))
                          if read(p)["attempts"][-1]["request"]==request]
                if path not in possible:
                    if not possible:
                        raise AssertionError(f"No archived V with the same input for {scope} {slot}")
                    path=possible[0]
            record=read(path)
            attempt=record["attempts"][-1]
            assert record["kind"]==kind and record["error"] is None and call_error(attempt) is None,path
            identical=attempt["request"]==judge_request(prompt,body,kind)
            assert identical or kind=="Q",path
            with self.lock:
                self.used[kind]+=1
                if not identical:
                    self.changed[scope]+=1
            return attempt["parsed"]
        return judge

    def label(self,cases,gold,jobs):
        _,signatures=g_jobs(cases,gold,jobs)
        return {key:self.labels[(*key,sig)] for key,sig in signatures.items()}


def label_live(gate,cases,gold,jobs):
    inputs,keys=g_jobs(cases,gold,jobs)
    assert not any(key is None for key in keys.values())
    first_scope={}
    for key,sig in keys.items():
        first_scope.setdefault(sig,key[0])

    def one(entry):
        i,(sig,body)=entry
        start=monotonic()
        label,_,attempts=gate.validated(Path("G"),"G",body,sig,i%4)
        return sig,(label,attempts,start,monotonic())

    with ThreadPoolExecutor(max_workers=24 if gate.online else 6) as pool:
        labels=dict(pool.map(one,enumerate(inputs.items())))
    records=[dict(scope=list(scope),step=step,fact_id=fid,key=sig,label=labels[sig][0])
             for (scope,step,fid),sig in keys.items()]
    windows=defaultdict(list)
    for sig,(_,tries,start,finish_time) in labels.items():
        gate.logical_by_scope[first_scope[sig]]["G"]+=1
        gate.logical_by_scope[first_scope[sig]]["G_actual"]+=tries
    for key,sig in keys.items():
        windows[key[0]].append(labels[sig][2:])
    for scope,durations in windows.items():
        gate.logical_by_scope[scope]["g_seconds"]=max(t[1] for t in durations)-min(t[0] for t in durations)
    return {key:labels[sig][0]["answer_relation"] if labels[sig][0] else None for key,sig in keys.items()},records


def cases_from_development(args):
    groups=split_groups(read(args.dev_input))
    assert sum(map(len,groups.values()))==50
    cases={}
    roster={(r["group"],r["id"]):r for r in read(args.old/"R0_ROSTER.json")}
    assert sum(r["role_fallback"] for r in roster.values())==2
    for g,pool in groups.items():
        for q,raw in pool.items():
            row=roster[g,q]
            cases[g,q]=merge_linked_roles(validate_case(raw,g,q,args.conditions_dir)|
                {k:row[k] for k in ("conditions","answer_role","linked_roles","role_fallback")})
    return cases,roster


def load_r0_alignments(args, cases, roster, frozen):
    current={}
    for r in read(args.old/"R0_RETRIES.json"):
        scope=tuple(r["scope"])
        assert roster[scope]["role_fallback"] and not r["success"]
        attempt=r["raw_attempts"][-1]
        request=attempt["request"]
        assert request["messages"][0]["content"]==frozen["R0"] and call_error(attempt) is None
        shared=json.loads(request["messages"][1]["content"])
        mapped=merge_linked_roles(augment_roles(shared,attempt["parsed"]))
        assert mapped["r0_answer_role_aligned"] and not mapped["role_fallback"]
        roles={("A" if c["id"]=="A" else norm(c["text"])):c["role"] for c in mapped["conditions"]}
        original=cases[scope]
        case=augment_roles(original,dict(answer_role=mapped["answer_role"],linked_roles=mapped["linked_roles"],
                   condition_roles={c["id"]:roles["A" if c["id"]=="A" else norm(c["text"])]
                                    for c in original["conditions"]}))
        case=merge_linked_roles(case)|{"r0_answer_role_aligned":True}
        assert not case["role_fallback"]
        current[scope]=case
    assert len(current)==2 and {g for g,_ in current}=={"DSW7","V31"}
    return current


def path_for(root,scope):
    return root/"V1/results"/component(scope[0])/component(scope[1])/(scope[2]+".jsonl")


def linear(scope,case,judge,frozen,workers,prior=None,*,m21=False):
    try:
        return run_chain(case,judge,frozen,pool=workers,frozen_rows=prior,
                         rules=RuleSet(revised=True,behavioral=True,structural=True,m21=m21))
    except Exception as error:
        raise RuntimeError(f"Chain failed for {scope}") from error


def finish(cases,scope_rows,gold,labeller,*,m21=False):
    references={s:reference_value(gold[s[0]][s[1]]) for s in scope_rows}
    extras={s:expanded_g_pool(cases[s[:2]],references[s],items) for s,items in scope_rows.items()}
    policy={s:RuleSet(revised=True,behavioral=True,structural=True,m21=m21,numeric_answer=numeric_reference(ref))
            for s,ref in references.items()}
    return finish_pipeline(scope_rows,labeller,rules=policy,extra_g=extras)


def cpu_development(args, frozen, *, verify=False):
    cases,roster=cases_from_development(args)
    ref=read(args.dev_gold)
    cached={(tuple(r["scope"]),r["step"],r["fact_id"],r["key"]):r["label"]["answer_relation"]
            for r in read(args.old/"G_LABELS.json") if r["label"]}
    old=FrozenDevelopment(args.old,args.static,cached,"development")

    def one(scope):
        prior={r["step"]:r for r in rows(path_for(args.old,scope))}
        return scope,linear(scope,cases[scope[:2]],old.bind(scope,frozen),frozen,docs,prior)

    scopes=[(*key,v) for key in cases for v in "ab"]
    with ThreadPoolExecutor(max_workers=6) as docs, ThreadPoolExecutor(max_workers=8) as pool:
        pending=dict(pool.map(one,scopes))
    complete=finish(cases,pending,ref,lambda jobs:old.label(cases,ref,jobs))
    phase=args.root/"freeze_run"/"CPU_PATCH"
    for scope,chain in complete.items():
        path=path_for(phase,scope)
        if verify:
            assert rows(path)==chain,path
        else:
            dump_rows(path,chain)
    assert sum(map(len,complete.values()))==1126
    audit=dict(chains=len(complete),steps=1126,requests=dict(old.used),model_calls=0,
               archived_q_context_differences=[dict(scope=list(s),steps=n) for s,n in sorted(old.changed.items())])
    audit_path=phase/"CPU_REUSE.json"
    if verify:
        assert read(audit_path)==audit
    else:
        save(audit_path,audit)
    return cases,roster


def run_scopes(gate,frozen,cases,scopes,*,verify=False,m21=False):
    timing={}
    order=sorted(scopes,key=lambda s:len(cases[s[:2]]["steps"]),reverse=True)

    def one(entry):
        i,scope=entry
        start=monotonic()
        folder=Path(*(component(p) for p in scope))
        counts=gate.logical_by_scope[scope]
        lock=Lock()

        def judge(kind,prompt,body,slot):
            assert frozen[kind]==prompt and kind in ("T","D","Q","V")
            raw=gate.call(folder,kind,body,slot,i%4)
            receipt=read(gate.root/"receipts"/folder/f"{slot}.json")
            with lock:
                counts[kind]+=1
                counts[kind+"_actual"]+=len(receipt["attempts"])
            return raw

        chain=linear(scope,cases[scope[:2]],judge,frozen,docs,m21=m21)
        timing[scope]=dict(seconds=monotonic()-start,steps=len(chain))
        gate.done(scope[0])
        return scope,chain

    with ThreadPoolExecutor(max_workers=40 if gate.online else 6) as docs, ThreadPoolExecutor(
            max_workers=24 if gate.online else 6) as pool:
        built=dict(pool.map(one,enumerate(order)))
    assert set(built)==set(scopes)
    return {s:built[s] for s in scopes},timing


def output(gate, results, labels, timing, extra, *, verify=False):
    check=lambda p,data: (read(p)==data if verify else (save(p,data) or True))
    for scope,records in results.items():
        path=path_for(gate.root,scope)
        if verify:
            assert rows(path)==records,path
        else:
            dump_rows(path,records)
    assert check(gate.root/"G_LABELS.json",labels)
    assert gate.used==set((gate.root/"receipts").rglob("*.json"))
    stats=dict(chains=len(results),steps=sum(map(len,results.values())),counts=gate.counts,
               scope_counts=[dict(scope=list(scope),**values,**gate.logical_by_scope[scope])
                             for scope,values in sorted(timing.items())],**extra)
    if verify:
        before=read(gate.root/"ONLINE_SUMMARY.json")
        assert before["counts"]==stats["counts"]
        for a,b in zip(before["scope_counts"],stats["scope_counts"],strict=True):
            assert {k:v for k,v in a.items() if not k.endswith("seconds")}=={
                k:v for k,v in b.items() if not k.endswith("seconds")}
        save(gate.root/"REPLAY.json",dict(chains=stats["chains"],steps=stats["steps"],inconsistencies=0,
                                         receipts=len(gate.used)))
    else:
        save(gate.root/"ONLINE_SUMMARY.json",stats|{"online_seconds":monotonic()-gate.begin})


def clients_from(args):
    service=read(args.service)
    assert (service["model"],service["tp"],service["replicas"],service["context"],service["precision"])==(
        "Qwen3.5-27B",1,4,32768,"BF16")
    return [transport(e) for e in service["endpoints"]]


def smoke(args,frozen):
    clients=clients_from(args)
    cond=[{"id":"c1","text":"The museum opened in 1998","role":"museum"},
          {"id":"A","text":"Asked: the name of the museum","role":"museum"}]
    q=dict(conditions=cond,ledger={"premises":[]},current_step={"queries":["museum archive"]},
           thinking=[dict(id="N1",text="Orva Museum opened in 1998 and meets the requirement.")],
           submitted=[],evidence=[dict(id="E1",object="Orva Museum",role="museum",
                         quote="Orva Museum opened in 1998.",old=False)])
    v=dict(conditions=cond,object="Orva Museum",reason="Wrong opening year",facts=[],
           context=[dict(id="N1",text="Orva Museum opened in 1980, so I rule it out.")])
    tests=[("Q0",{"question":"Which museum opened in 1998?"}),("R0",role_request({"conditions":cond})),
           ("Q",q),("V",v),("Q",q|{"evidence":[]})]

    def one(pair):
        i,(kind,body)=pair
        reply=clients[i%4].complete(judge_request(frozen[kind],body,kind))
        ok=call_error(reply) is None and (parse_kind(kind,reply["parsed"],body) is not None
                 if kind in {"Q0","R0"} else smoke_schema(kind,reply["parsed"]))
        return dict(kind=kind,replica=i%4,passed=ok,receipt=reply)

    with ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(one,enumerate(tests)))
    save(args.root/"SMOKE.json",dict(expected=5,passed=sum(r["passed"] for r in results),checks=results))
    assert all(r["passed"] for r in results)


def stage_a(args,frozen,verify):
    assert read(args.root/"SMOKE.json")["passed"]==5
    root=args.root/"freeze_run"
    gate=M2Gateway(root/"alignment",[ReadOnlyR0()]*4 if verify else clients_from(args),frozen,not verify)
    cases,roster=cases_from_development(args)
    corrected=load_r0_alignments(args,cases,roster,frozen)
    cases.update(corrected)
    audit=[dict(scope=list(s),before={k:roster[s][k] for k in ("answer_role","linked_roles","conditions","role_fallback")},
                after={k:case[k] for k in ("answer_role","linked_roles","conditions","role_fallback","r0_answer_role_aligned")})
           for s,case in corrected.items()]
    scopes=[(*scope,v) for scope in corrected for v in "ab"]
    built,timing=run_scopes(gate,frozen,cases,scopes,verify=verify)
    gold=read(args.dev_gold)
    labels=[]

    def label(jobs):
        result,entries=label_live(gate,cases,gold,jobs)
        labels.extend(entries)
        return result

    aligned=finish(cases,built,gold,label)
    assert all(stat["unjudged"]==stat["fallbacks"]==0 for stat in gate.counts.values())
    output(gate,aligned,labels,timing,dict(alignments=audit),verify=verify)
    for scope in [(*s,v) for s in cases for v in "ab"]:
        target=path_for(root,scope)
        records=aligned[scope] if scope in aligned else rows(path_for(root/"CPU_PATCH",scope))
        if verify:
            assert rows(target)==records,target
        else:
            dump_rows(target,records)
    if verify:
        cpu_development(args,frozen,verify=True)
        save(root/"DEVELOPMENT_REPLAY.json",dict(chains=100,steps=1126,inconsistencies=0,unjudged=0,
             fallbacks=0,r0_aligned=2,alignments=audit))


def frame_blind(gate,frozen,roster,cases):
    questions={}
    for item in roster:
        key=(item["group"],item["qid"])
        question=cases[item["group"],item["trajectory_id"]]["question"]
        assert questions.setdefault(key,question)==question
    assert len(questions)==len({(r["group"],r["qid"]) for r in roster})

    def one(pair):
        index,((group,qid),question)=pair
        start=monotonic()
        folder=Path("questions")/component(group)/component(qid)
        conditions,_,q0_count=gate.validated(folder,"Q0",{"题目原文":question},"Q0",index%4)
        body=role_request({"conditions":conditions})
        framed,_,r0_count=gate.validated(folder,"R0",body,"R0",index%4)
        return (group,qid),dict(conditions=framed["conditions"],answer_role=framed["answer_role"],
              linked_roles=framed["linked_roles"],role_fallback=False,
              r0_answer_role_aligned=framed["r0_answer_role_aligned"],q0_attempts=q0_count,r0_attempts=r0_count,
              question_seconds=monotonic()-start)

    with ThreadPoolExecutor(max_workers=16 if gate.online else 4) as pool:
        roles=dict(pool.map(one,enumerate(questions.items())))
    cached=set()
    for item in roster:
        group,qid,tid=item["group"],item["qid"],item["trajectory_id"]
        info=roles[group,qid]
        cases[group,tid].update({k:v for k,v in info.items() if k not in {"question_seconds","q0_attempts","r0_attempts"}})
        if (group,qid) not in cached:
            cached.add((group,qid))
            gate.logical_by_scope[group,tid,"a"].update(Q0=1,R0=1,Q0_actual=info["q0_attempts"],
                  R0_actual=info["r0_attempts"],question_seconds=info["question_seconds"])
    return [dict(group=g,qid=q,**{k:v for k,v in value.items() if k!="question_seconds"})
            for (g,q),value in roles.items()]


def stage_b(args,frozen,verify):
    from m21_cohort import MANIFEST, verify_seal
    assert read(ROOT/"STAGE1_GATE.json")["passed"]
    root=args.root/"blind50_run"
    cohort=verify_seal(root)
    assert read(args.root/"SMOKE.json")["passed"]==5
    roster=cohort["roster"]
    data=read(root/"INPUTS.internal.json")
    cases={(g,tid):case for g,pool in data.items() for tid,case in pool.items()}
    gate=M2Gateway(root,[ReadOnlyR0()]*4 if verify else clients_from(args),frozen,not verify)
    roles=frame_blind(gate,frozen,roster,cases)
    role_path=root/"Q0_R0_ROSTER.json"
    if verify:
        assert read(role_path)==roles
    else:
        save(role_path,roles)
    scopes=[(r["group"],r["trajectory_id"],"a") for r in roster]+[
        (r["group"],r["trajectory_id"],"b") for r in roster if r["stability"]]
    assert len(scopes)==68
    built,timing=run_scopes(gate,frozen,cases,scopes,verify=verify,m21=True)
    before_g=monotonic()-gate.begin
    # The reference file is opened only after all trajectory-level Q/V requests have returned.
    gold=read(root/"GOLD.internal.json")
    labels=[]

    def label(jobs):
        result,entries=label_live(gate,cases,gold,jobs)
        labels.extend(entries)
        return result

    result=finish(cases,built,gold,label,m21=True)
    output(gate,result,labels,timing,dict(cohort_sha256=digest(root/MANIFEST),
           r0_aligned=sum(r["r0_answer_role_aligned"] for r in roles),
           no_g_seconds=before_g),verify=verify)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("cpu","smoke","stage-a","replay-a","stage-b","replay-b"))
    for name in ("root","old","static","dev-input","dev-gold","conditions-dir","service"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    assert digest(a.dev_input)=="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"
    frozen=prompts()
    if a.mode=="cpu":
        cpu_development(a,frozen)
    elif a.mode=="smoke":
        from m21_cohort import verify_seal
        assert read(ROOT/"STAGE1_GATE.json")["passed"]
        verify_seal(a.root/"blind50_run")
        smoke(a,frozen)
    elif a.mode in ("stage-a","replay-a"):
        stage_a(a,frozen,a.mode=="replay-a")
    else:
        stage_b(a,frozen,a.mode=="replay-b")
