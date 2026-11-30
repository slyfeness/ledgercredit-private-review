"""Run V31 pass b by importing the verified v31fix modules read-only."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from threading import Lock
from time import monotonic
from types import SimpleNamespace

import run_v201 as frozen
import qwen_v201 as judge
from verify_v201 import replay

FIXED_SHA="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


class CachedRolesOnly:
    def complete(self, request):
        raise AssertionError("No exact frozen R0 receipt for this request.")


def smoke(control,service,out):
    receipt=frozen.read(service)
    assert receipt["context"]==32768
    endpoints=receipt["endpoints"]
    cond=[{"id":"c1","text":"机构在1998年开放"},{"id":"A","text":"机构名称"}]
    t=dict(conditions=cond,queries=["Nera Institute opening year"],prior=[])
    q=dict(current_step=dict(action="search",queries=["Nera Institute opening year"],
              targets=[dict(object="Nera Institute",conditions=["c1"])]),
           conditions=[c|{"role":"institution"} for c in cond],
           evidence=[dict(id="E1",doc="archive:4",object="Nera Institute",quote="The institute opened in 1998.",
                          conditions=[dict(id="c1",effect="支持")],source_step=1,source="本步新文档")],
           ledger=dict(bet=None,confirmed=[],rejected=[],conflicts=[],leads=[],linked=[]),submitted=[],
           thinking=[dict(id="N1",text="Nera Institute opened in 1998, so this condition matches.")])
    tests=[("T",t,i) for i in range(4)]+[("Q",q,0)]

    def one(test):
        kind,body,replica=test
        prompt=judge.prompt_path(control,kind,"microcot").read_text(encoding="utf8")
        a=judge.transport(endpoints[replica]).complete(judge.wire(prompt,body,"microcot"))
        checks=judge.reasoning_checks(a)
        valid=judge.enum_schema(kind,body,a["parsed"])
        passed=(valid and a["http_status"]==200 and a["finish_reason"]=="stop" and
                bool(checks) and all(checks.values()) and type(a["output_tokens"]) is int
                and judge.policy_error(a,smoke=True) is None)
        return dict(kind=kind,replica=replica,passed=passed,valid_enums=valid,**checks,attempt=a)

    with ThreadPoolExecutor(max_workers=5) as pool:
        rows=list(pool.map(one,tests))
    n=sum(r["passed"] for r in rows)
    mean=sum(r["attempt"]["output_tokens"] for r in rows)/5 if n==5 else None
    go=n==5 and mean<400
    frozen.save(out,dict(passed=n,expected=5,gate_passed=go,mean_completion_tokens=mean,cases=rows))
    assert go,"Five no-thinking checks failed."
    print("Arm B smoke: 5/5",flush=True)


def run(args):
    begin=monotonic()
    out=args.work/"results_B_v201"
    assert sha(args.input)==FIXED_SHA
    original=frozen.read(args.prior/"holdout42/SUMMARY.json")
    assert original["input_sha256"]==FIXED_SHA and original["passes"]==["a"]
    groups=frozen.split_groups(frozen.read(args.input))
    cases={("V31",q):frozen.validate_case(row,"V31",q,args.conditions_dir) for q,row in groups["V31"].items()}
    assert (len(cases),sum(len(v["steps"]) for v in cases.values()))==(26,324)
    for case in cases.values():
        assert all(frozen.query_actions(s)==(s["query"],[]) for s in case["steps"])
    prompts={k:judge.prompt_path(args.control,k,"microcot").read_text(encoding="utf8") for k in frozen.KINDS}
    prompt_hashes={k:sha256(v.encode()).hexdigest() for k,v in prompts.items()}
    ledger_sha=sha(args.control/"ledger_v201.py")
    assert original["prompt_sha256"]==prompt_hashes and original["ledger_sha256"]==ledger_sha
    current=frozen.read(args.service)
    prior_service=frozen.read(args.prior/"serving/SERVICE.json")
    assert all(current[k]==prior_service[k] for k in ("model","replicas","tp","context","precision"))
    clients=judge.checked_clients(current,args.job,out,frozen.save,args.smoke)
    universe={(g,q):dict(question=row["question"],conditions=frozen.case_conditions(row,g,q,args.conditions_dir)[0])
              for g,members in groups.items() for q,row in members.items()}
    roles=[x for x in frozen.read(args.prior/"holdout42/R0_ROSTER.json") if x["group"]=="V31"]
    a_hash={q:sha(args.prior/"holdout42/results/V31"/q/"a.jsonl") for _,q in cases}
    roster=dict(subset="V31",items=[dict(group=g,id=q,steps=len(v["steps"])) for (g,q),v in cases.items()],
                steps=324,total=26)
    manifest=dict(roster=roster,input_sha256=FIXED_SHA,prompt_sha256=prompt_hashes,job=args.job,passes=["b"],
                  arm="microcot",service_sha256=sha(args.service),ledger_sha256=ledger_sha,b_a_sha256=a_hash)
    frozen.save(out/"RUN_MANIFEST.json",manifest)
    counts={k:Counter() for k in frozen.KINDS}
    completed=Counter(V31=0)
    guard=Lock()
    requests=0

    def progress():
        return dict(counts=counts,requests=requests,completed=completed,seconds=round(monotonic()-begin,2))

    def report(kind,row,reused):
        nonlocal requests
        with guard:
            n=len(row["attempts"])
            requests+=n
            counts[kind].update(logical=1,requests=n,reused_requests=n if reused else 0,
                new_requests=0 if reused else n,unjudged=int(bool(row["error"])),
                parse_retries=int(row["parse_retry"]),
                parse_unjudged=int(row["error"] in ("json_parse_failed","json_not_object")),
                truncated=sum(a["finish_reason"]=="length" for a in row["attempts"]))
            if requests==1 or requests%50<n:
                frozen.save(out/"PROGRESS.json",progress())

    def worker(group,qid,server,pool):
        folder=Path(frozen.component(group))/frozen.component(qid)/"b"
        call=frozen.Caller(out/"receipts"/folder,clients[server],report,"microcot")
        rows=frozen.run_chain(framed[group,qid],call,prompts,pool=pool)
        assert [r["step"] for r in rows]==[s["step"] for s in cases[group,qid]["steps"]]
        frozen.dump_rows(out/"results"/folder.with_suffix(".jsonl"),rows)
        with guard:
            completed[group]+=1
            frozen.save(out/"PROGRESS.json",progress())
        return group,qid,"b",rows

    with ExitStack() as stack:
        docs=[stack.enter_context(ThreadPoolExecutor(max_workers=12)) for _ in clients]
        workers=[stack.enter_context(ThreadPoolExecutor(max_workers=6)) for _ in clients]
        framed,role_roster=frozen.prepare_roles(cases,prompts["R0"],[CachedRolesOnly()]*4,workers,
                                      args.prior/"r0",report,"microcot",universe=universe)
        assert role_roster==roles
        assert counts["R0"]["logical"]==counts["R0"]["reused_requests"]==len({r["cache_key"] for r in roles})
        assert counts["R0"]["new_requests"]==0
        frozen.save(out/"R0_ROSTER.json",role_roster)
        ordered=sorted(cases,key=lambda k:len(cases[k]["steps"]),reverse=True)
        tasks=[workers[i%4].submit(worker,g,q,i%4,docs[i%4]) for i,(g,q) in enumerate(ordered)]
        rows=[task.result() for task in as_completed(tasks)]
    assert completed=={"V31":26}
    summary=progress()|manifest
    frozen.save(out/"SUMMARY.json",summary)
    # Replay against the same exact cached R0 inputs. The reference caches are read-only.
    audit_args=SimpleNamespace(input=args.input,work=args.prior,conditions_dir=args.conditions_dir)
    verified=replay(audit_args,out,summary,rows,cases)
    overflow=[]
    for leaf in sorted((out/"receipts").rglob("*.json")):
        row=frozen.read(leaf)
        for a in row["attempts"]:
            if a["http_status"]!=400:
                continue
            raw=a.get("raw_response")
            if isinstance(raw,str):
                try:
                    raw=json.loads(raw)
                except ValueError:
                    raw={}
            detail=(raw or {}).get("error") or {}
            msg=detail.get("message","")
            if detail.get("param")=="input_tokens" or "maximum context length" in msg:
                g,q,v,step,*_=leaf.relative_to(out/"receipts").parts
                overflow.append(dict(group=g,trajectory=q,variant=v,step=int(step),kind=row["kind"],status=400))
    assert all(sha(args.prior/"holdout42/results/V31"/q/"a.jsonl")==h for q,h in a_hash.items())
    seal=dict(chains=26,steps=324,inconsistencies=0,context_overflows=overflow,request_audit=verified)
    frozen.save(out/"B_READY.json",seal)
    print("Arm B sealed:",json.dumps(seal,ensure_ascii=False),flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    for name in ("input","conditions-dir","prior","work","control","service","smoke"):
        parser.add_argument("--"+name,type=Path)
    parser.add_argument("--job")
    parser.add_argument("--smoke-only",action="store_true")
    args=parser.parse_args()
    if args.smoke_only:
        smoke(args.control,args.service,args.smoke)
    else:
        run(args)
