"""Run the immutable v21 prompts, then G, then deterministic mechanism writing."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from threading import Event, Lock
from time import monotonic

from ledger_v21 import run_chain,finish_pipeline
from g_v201 import g_label,reference_value
from qwen_v201 import wire,transport,reasoning_checks
from run_v201 import read,save,dump_rows,component,split_groups,validate_case,case_conditions,prepare_roles,input_keys

FIXED_INPUT="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"
GROUPS={"BCP10":(10,106),"SAGE7":(7,59),"DSW7":(7,74),"V31":(26,324)}
KINDS=("R0","T","D","Q","V","G")
FORBIDDEN={"gold","reference_answer","answer_relation","正确答案","deletion_labels","ideal_labels"}
RETRYABLE={"output_truncated","json_not_object"}
FALLBACK={
    "T":dict(targets=[dict(object="未知",role=None,conditions=[])],repeat_of=None,self_constraints=[]),
    "D":dict(facts=[]),
    "Q":dict(discussed=[],assumptions=[],bet=None),
    "V":dict(actually_rejected=None,verdict="说不清",in_question=None),
    "G":dict(),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load_prompts(root):
    return {kind:(root/f"prompt_v21_{kind}.txt").read_text(encoding="utf8") for kind in KINDS}


def call_error(attempt):
    if attempt["http_status"]!=200:
        return attempt.get("error") or "service_error"
    flags=reasoning_checks(attempt)
    if not flags or not all(flags.values()):
        return "service_response_invalid"
    if attempt["finish_reason"]=="length":
        return "output_truncated"
    if attempt["finish_reason"]!="stop":
        return "service_response_invalid"
    if not isinstance(attempt["parsed"],dict):
        return "json_not_object"
    return None


def judge_request(prompt,body,kind):
    request=wire(prompt,body,"microcot")
    if kind=="T":
        request["max_tokens"]=768
    return request


def retry_request(kind,request,error):
    return request|{"presence_penalty":0.5} if kind=="T" and error=="output_truncated" else request


class Gateway:
    def __init__(self,root,clients,prompts,online,*,reuse_d=None):
        self.root,self.clients,self.prompts,self.online=root,clients,prompts,online
        self.reuse_d=reuse_d
        self.lock=Lock()
        self.stop=Event()
        self.counts={k:Counter() for k in KINDS}
        self.used=set()
        self.completed=Counter()
        self.fallback_log=[]
        self.begin=monotonic()

    def state(self):
        return dict(counts=self.counts,completed=dict(self.completed),elapsed=round(monotonic()-self.begin,2))

    def fail(self,detail):
        self.stop.set()
        if self.online and not (self.root/"ENGINEERING_FAIL.json").exists():
            save(self.root/"ENGINEERING_FAIL.json",detail)
        if self.online:
            save(self.root/"PROGRESS.json",self.state())
        raise RuntimeError(f"Judge failure: {detail}")

    def check_fallback_budget(self,kinds,*,final=False):
        for kind in kinds:
            count=self.counts[kind]
            samples=count["logical"]
            if (final or samples>=200) and count["fallbacks"]*200>samples:
                self.fail(dict(kind=kind,error="fallback rate exceeds 0.5%",fallbacks=count["fallbacks"],
                               logical=samples))

    def previous_d(self,kind,path,request):
        if kind!="D" or self.reuse_d is None:
            return None
        prior=self.reuse_d/path.relative_to(self.root/"receipts")
        if not prior.is_file():
            return None
        old=read(prior)
        attempts=old["attempts"]
        if (old["kind"]=="D" and old["error"] is None and attempts and
                all(a["request"]==request for a in attempts) and call_error(attempts[-1]) is None):
            return old|dict(reused=True)
        return None

    def call(self,folder,kind,body,slot,server):
        assert self.prompts[kind] is not None and kind!="R0"
        if kind=="G":
            assert set(body)=={"question","conditions","reference_answer","fact"}
        else:
            assert not FORBIDDEN.intersection(input_keys(body))
        request=judge_request(self.prompts[kind],body,kind)
        path=self.root/"receipts"/folder/f"{slot}.json"
        assert path not in self.used
        if path.is_file():
            receipt=read(path)
        else:
            assert self.online
            if self.stop.is_set():
                raise RuntimeError("The Judge run has already stopped.")
            receipt=self.previous_d(kind,path,request)
            if receipt is None:
                first=self.clients[server].complete(request)
                attempts=[first]
                first_error=call_error(first)
                if first_error in RETRYABLE and not self.stop.is_set():
                    attempts.append(self.clients[server].complete(retry_request(kind,request,first_error)))
                receipt=dict(kind=kind,attempts=attempts,error=call_error(attempts[-1]),reused=False)
            save(path,receipt)
        attempts=receipt["attempts"]
        first_error=call_error(attempts[0])
        assert receipt["kind"]==kind and attempts[0]["request"]==request,path
        assert len(attempts)==1 or (len(attempts)==2 and first_error in RETRYABLE and
                                    attempts[1]["request"]==retry_request(kind,request,first_error)),path
        error=call_error(attempts[-1])
        assert error==receipt["error"]
        reused=receipt["reused"]
        fallback=error in RETRYABLE
        detail=dict(kind=kind,scope=folder.as_posix(),slot=slot,error=error)
        with self.lock:
            self.used.add(path)
            self.counts[kind].update(logical=1,calls=0 if reused else len(attempts),reused=int(reused),
                reused_attempts=len(attempts) if reused else 0,unjudged=int(bool(error)),fallbacks=int(fallback),
                truncated=sum(a["finish_reason"]=="length" for a in attempts),
                json_retries=int(len(attempts)>1 and first_error=="json_not_object"),
                truncation_retries=int(len(attempts)>1 and first_error=="output_truncated"))
            if fallback:
                self.fallback_log.append(detail)
                if self.online:
                    save(self.root/"FALLBACKS.json",self.sorted_fallbacks())
            elif error:
                self.fail(detail)
            # Wait for one fallback to be representable before applying the online stop.
            self.check_fallback_budget((kind,),final=False)
            if self.online and (error or len(self.used)%50==0):
                save(self.root/"PROGRESS.json",self.state())
        return FALLBACK[kind]|{"_fallback":True} if fallback else attempts[-1]["parsed"]

    def sorted_fallbacks(self):
        return sorted(self.fallback_log,key=lambda r:(r["kind"],r["scope"],r["slot"]))

    def done(self, key):
        with self.lock:
            self.completed[key]+=1
            if self.online:
                save(self.root/"PROGRESS.json",self.state())


class ReadOnlyR0:
    def complete(self, _):
        raise AssertionError("Expected the exact existing R0 receipt.")


def cases_and_roles(args, promises, gateway):
    groups=split_groups(read(args.input))
    assert set(groups)==set(GROUPS)
    cases={(g,q):validate_case(row,g,q,args.conditions_dir) for g,items in groups.items() for q,row in items.items()}
    actual={g:(sum(k[0]==g for k in cases),sum(len(r["steps"]) for (x,_),r in cases.items() if x==g)) for g in groups}
    assert actual==GROUPS
    assert all(q and q.strip() and "open None" not in q for (g,_),r in cases.items()
               if g=="V31" for s in r["steps"] for q in s["query"])
    universe={(g,q):dict(question=row["question"],conditions=case_conditions(row,g,q,args.conditions_dir)[0])
              for g,items in groups.items() for q,row in items.items()}

    def r0_receipt(kind,row,reused):
        assert kind=="R0" and reused and not row["error"] and len(row["attempts"])==1
        assert not call_error(row["attempts"][0])
        with gateway.lock:
            gateway.counts["R0"].update(logical=1,reused=1,calls=0,unjudged=0,truncated=0,json_retries=0)

    framed,roles=prepare_roles(cases,promises["R0"],[ReadOnlyR0()]*len(gateway.clients),args.workers,
                                args.prior/"r0",r0_receipt,"microcot",universe=universe)
    frozen={ (r["group"],r["id"]):r for sub in ("pilot8","holdout42")
             for r in read(args.prior/sub/"R0_ROSTER.json")}
    assert len(frozen)==len(roles)==50
    assert frozen=={(r["group"],r["id"]):r for r in roles}
    return framed,roles


def chain_folder(scope):
    return Path(*(component(part) for part in scope))


def g_jobs(cases, gold, jobs):
    unique={}
    deliver={}
    for j in jobs:
        g,q,v=j["scope"]
        ref=reference_value(gold.get(g,{}).get(q))
        if ref is None:
            deliver[j["key"]]=None
            continue
        case=cases[g,q]
        fact=j["fact"]
        body=dict(question=case["question"],conditions=case["conditions"],reference_answer=ref,
                  fact={k:fact[k] for k in ("object","role","quote","conditions")})
        sig=sha256(json.dumps([g,q,fact["id"],body],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        unique[sig]=body
        deliver[j["key"]]=sig
    return unique,deliver


def run(args,prompts,online):
    if online:
        service=read(args.service)
        assert (service["model"],service["tp"],service["replicas"],service["context"],service["precision"])==(
            "Qwen3.5-27B",1,4,32768,"BF16")
        gate=read(args.smoke)
        assert gate["passed"]==gate["expected"]==5
        clients=[transport(u) for u in service["endpoints"]]
    else:
        clients=[ReadOnlyR0()]*4
    gate=Gateway(args.work,clients,prompts,online,reuse_d=args.reuse_d if online else None)
    with ExitStack() as stack:
        docs=[stack.enter_context(ThreadPoolExecutor(max_workers=12 if online else 3)) for _ in clients]
        args.workers=[stack.enter_context(ThreadPoolExecutor(max_workers=6 if online else 2)) for _ in clients]
        cases,roles=cases_and_roles(args,prompts,gate)
        expected=[(g,q,v) for g,q in cases for v in ("a","b")]
        order=sorted(cases,key=lambda k:len(cases[k]["steps"]),reverse=True)

        def chain(scope,server):
            g,q,v=scope
            folder=chain_folder(scope)
            def judge(kind,prompt,body,slot):
                assert prompt==prompts[kind]
                return gate.call(folder,kind,body,slot,server)
            r=run_chain(cases[g,q],judge,prompts,pool=docs[server])
            private=args.work/"unscored"/folder.with_suffix(".jsonl")
            if online:
                assert not any("mechanisms" in row for row in r)
                dump_rows(private,r)
            else:
                assert r==[json.loads(l) for l in private.read_bytes().splitlines()],scope
            gate.done(g)
            return scope,r

        if online:
            save(args.work/"R0_ROSTER.json",roles)
        else:
            assert roles==read(args.work/"R0_ROSTER.json")
        tasks=[args.workers[i%4].submit(chain,(g,q,v),i%4)
               for i,(g,q) in enumerate(order) for v in ("a","b")]
        finished=dict(task.result() for task in as_completed(tasks))
    assert set(finished)==set(expected) and len(finished)==100
    assert sum(map(len,finished.values()))==1126
    gate.check_fallback_budget(("T","D","Q","V"),final=True)
    built={s:finished[s] for s in expected}
    if online:
        save(args.work/"CHAINS_DONE.json",dict(chains=100,steps=1126))
        print("All 100 chains sealed. Starting G.",flush=True)

    def label(jobs):
        assert set(built)==set(expected)
        uniq,delivery=g_jobs(cases,read(args.gold),jobs)
        def one(entry):
            i,(sig,body)=entry
            raw=gate.call(Path("G"),"G",body,sig,i%4)
            return sig,g_label(raw)
        with ThreadPoolExecutor(max_workers=24 if online else 4) as pool:
            labels=dict(pool.map(one,enumerate(uniq.items())))
        gate.check_fallback_budget(("G",),final=True)
        posting={}
        payload=[]
        for key,sig in delivery.items():
            value=labels.get(sig)
            posting[key]=value["answer_relation"] if value else None
            scope,step,fact=key
            payload.append(dict(scope=list(scope),step=step,fact_id=fact,key=sig,label=value))
        stats=dict(facts=len(jobs),unique_requests=len(uniq),missing_reference=sum(v is None for v in delivery.values()),
                   invalid=sum(r["key"] is not None and r["label"] is None for r in payload),
                   labels=Counter(v for v in posting.values() if v is not None))
        if online:
            dump_rows(args.work/"G_LABELS.jsonl",payload)
            save(args.work/"G_SUMMARY.json",stats)
            print("G sealed. Writing mechanisms.",flush=True)
        else:
            assert payload==[json.loads(x) for x in (args.work/"G_LABELS.jsonl").read_bytes().splitlines()]
            assert stats==read(args.work/"G_SUMMARY.json")
        return posting

    final=finish_pipeline(built,label)
    for (g,q,v),rows in final.items():
        path=args.work/"results"/component(g)/component(q)/f"{v}.jsonl"
        if online:
            dump_rows(path,rows)
        else:
            assert rows==[json.loads(l) for l in path.read_bytes().splitlines()],path
    assert gate.used==set((args.work/"receipts").rglob("*.json"))
    inputs=dict(input_sha256=digest(args.input),service_sha256=digest(args.service),
                prompt_sha256={k:digest(args.reference/f"prompt_v21_{k}.txt") for k in KINDS})
    fallbacks=gate.sorted_fallbacks()
    out=dict(chains=100,steps=1126,counts=gate.counts,completed=gate.completed,fallbacks=fallbacks,**inputs)
    if online:
        save(args.work/"FALLBACKS.json",fallbacks)
        save(args.work/"SUMMARY.json",out|{"seconds":round(monotonic()-gate.begin,2)})
        print("Mechanisms written for 1126 rows.",flush=True)
    else:
        assert fallbacks==read(args.work/"FALLBACKS.json")
        production=read(args.work/"SUMMARY.json")
        assert out=={k:v for k,v in production.items() if k!="seconds"}
        save(args.work/"REPLAY.json",out|dict(inconsistencies=0))
        print("Exact offline replay: 100 chains, 1126 rows, 0 inconsistencies.",flush=True)


def smoke(args,prompts):
    svc=read(args.service)
    assert svc["context"]==32768 and svc["replicas"]==4
    clients=[transport(e) for e in svc["endpoints"]]
    conditions=[dict(id="c1",text="Workshop opening year",role="workshop"),
                dict(id="A",text="Workshop name",role="workshop")]
    t=dict(conditions=conditions,queries=["Nera Glassworks opening year"],prior=[])
    q=dict(conditions=conditions,ledger={"premises":[]},current_step={"queries":t["queries"]},
           thinking=[dict(id="N1",text="Nera Glassworks opened in 1998 and fits the requirement.")],
           submitted=[],evidence=[dict(id="E1",object="Nera Glassworks",role="workshop",
                                      quote="Nera Glassworks opened in 1998.",old=False)])
    doc=dict(conditions=conditions,step_query={"searches":t["queries"],"opens":[]},
             document=dict(id="local:1",header=dict(title="Nera Glassworks",date=None,author=None,
                 default_object="Nera Glassworks"),sentences=[dict(id="S1",text=q["evidence"][0]["quote"])]))
    v=dict(conditions=conditions,object="Nera Glassworks",reason="Wrong opening year",
           context=[dict(id="N1",text="I rule out Nera Glassworks because it opened in 1980.")],facts=[])
    samples=[("T",t,0),("D",doc,1),("Q",q,2),("V",v,3),("T",t,0)]
    required={"T":"targets","D":"facts","Q":"discussed","V":"actually_rejected"}
    def one(data):
        kind,body,i=data
        a=clients[i].complete(judge_request(prompts[kind],body,kind))
        err=call_error(a)
        return dict(kind=kind,replica=i,attempt=a,error=err,
                    passed=err is None and required[kind] in a["parsed"])
    with ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(one,samples))
    n=sum(r["passed"] for r in results)
    save(args.smoke,dict(passed=n,expected=5,cases=results))
    assert n==5,"Startup smoke failed."
    print("32K startup smoke 5/5.",flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("input","conditions-dir","reference","prior","gold","work","service","smoke","reuse-d"):
        p.add_argument("--"+k,type=Path)
    p.add_argument("--mode",choices=("smoke","run","replay"),required=True)
    args=p.parse_args()
    prompts=load_prompts(args.reference)
    if args.mode=="smoke":
        smoke(args,prompts)
    else:
        assert digest(args.input)==FIXED_INPUT
        run(args,prompts,args.mode=="run")
