"""Run M2.2 using fixed development receipts or a sealed cohort."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from threading import Lock
from time import monotonic
import json
import re

from g_v201 import reference_value
from ledger_v201 import new_document, role_request
from ledger_v21 import finish_pipeline, run_chain
from m2_run import M2Gateway, clients_from, frame_blind, label_live, path_for, q0_conditions
from replay_v212 import rows
from rules_m22 import premise_key, valid_p
from rules_v212 import RuleSet, numeric_reference
from run_v201 import component, dump_rows, read, save
from run_v21 import ReadOnlyR0, RETRYABLE, call_error, g_jobs, judge_request
from upstream_v214 import expanded_g_pool

ROOT=Path(__file__).resolve().parents[1]
DESIGN=("old50","prior60","dev50_new")
EXPECTED=dict(zip(DESIGN,((50,100,1126),(60,78,759),(50,68,679)),strict=True))
FILES={"Q0":"prompt_m2_Q0.txt",**{k:f"prompt_v21_{k}.txt" for k in ("R0","T","D","G")},
       **{k:f"prompt_v22_{k}.txt" for k in ("P","Q")}}
STAGE1=frozenset(("Q","P"))
STAGE2=frozenset(FILES)


def check_manifest():
    entries=[ln.split(maxsplit=1) for ln in (ROOT/"SHA256SUMS").read_text(encoding="utf-8-sig").splitlines()]
    assert len(entries)==10 and len({f for _,f in entries})==10
    for sig,name in entries:
        assert sha256((ROOT/name).read_bytes()).hexdigest()==sig,name
    freeze=(ROOT/"reference/M2_FREEZE_RECORD.md").read_text(encoding="utf8")
    for name in STAGE2-STAGE1:
        signature=sha256((ROOT/"reference"/FILES[name]).read_bytes()).hexdigest()
        assert re.search(rf"^\| `{name}` \| [^\n]*{signature}",freeze,re.M),name
    return {k:(ROOT/"reference"/file).read_text(encoding="utf8") for k,file in FILES.items()}


def valid_q(raw):
    return (isinstance(raw.get("discussed"),list) and isinstance(raw.get("assumptions"),list) and
            "bet" in raw and (raw["bet"] is None or isinstance(raw["bet"],str)))


class M22Gateway(M2Gateway):
    def __init__(self,root,clients,frozen,online,allowed,*,p_root=None,p_frozen=None):
        super().__init__(root,clients,frozen,online)
        self.allowed=allowed
        self.counts["P"]=Counter()
        self.outgoing=Counter()
        self._p_locks=[Lock() for _ in range(256)]
        self._p_occurrences=Counter()
        self.p_root=root if p_root is None else p_root
        self.p_frozen=p_frozen

    def check_fallback_budget(self,kinds,*,final=False):
        active={k:self.counts[k] for k in kinds}
        active["total"]=sum(self.counts.values(),Counter())
        for kind,stat in active.items():
            n,bad=stat["logical"],stat["fallbacks"]
            if bad and (final or n>=200) and bad*200>=n:
                self.fail(dict(kind=kind,error="fallback rate must be below 0.5%",logical=n,fallbacks=bad))

    def call(self,folder,kind,body,slot,server):
        assert kind in self.allowed and kind in ("T","D","Q")
        if kind=="Q":
            return self._json(folder,kind,body,slot,server,valid_q)
        return super().call(folder,kind,body,slot,server)

    def validated(self,folder,kind,body,slot,server):
        assert kind in self.allowed and kind in ("Q0","R0","G")
        return super().validated(folder,kind,body,slot,server)

    def p_call(self,body,server):
        assert "P" in self.allowed and set(body)=={"question","conditions","reference_answer","premise"}
        key=premise_key(body)
        with self._p_locks[int(key[:2],16)]:
            with self.lock:
                self._p_occurrences[key]+=1
            return self._json(Path("P"),"P",body,key,server,valid_p)

    def _json(self,folder,kind,body,slot,server,validate):
        if self.stop.is_set():
            raise RuntimeError("M2.2 workload stopped")
        path=(self.p_root if kind=="P" else self.root)/"receipts"/folder/f"{slot}.json"
        from_baseline=False
        if kind=="P" and self.p_frozen is not None:
            frozen=self.p_frozen/f"{slot}.json"
            if frozen.is_file():
                path=frozen
                from_baseline=True
        request=judge_request(self.prompts[kind],body,kind)
        retryable=RETRYABLE|{"schema_invalid"}

        def error(attempt):
            return call_error(attempt) or (None if validate(attempt["parsed"]) else "schema_invalid")

        if not path.exists():
            assert self.online,path
            attempts=[]
            for _ in range(2):
                with self.lock:
                    self.outgoing[kind]+=1
                attempts.append(self.clients[server].complete(request))
                if error(attempts[-1]) not in retryable:
                    break
            save(path,dict(kind=kind,attempts=attempts,error=error(attempts[-1]),source=self.root.name))
        saved=read(path)
        attempts=saved["attempts"]
        first,last=error(attempts[0]),error(attempts[-1])
        assert saved["kind"]==kind and saved["error"]==last,path
        assert len(attempts)==(2 if first in retryable else 1),path
        original=attempts[0]["request"]
        assert all(a["request"]==original for a in attempts),path
        if kind=="P":
            original_body=json.loads(original["messages"][1]["content"])
            assert premise_key(original_body)==slot and original==judge_request(
                self.prompts["P"],original_body,"P"),path
        else:
            assert original==request,path
        with self.lock:
            if path not in self.used:
                self.used.add(path)
                historical=kind=="P" and saved["source"]!=self.root.name
                self.counts[kind].update(logical=1,calls=0 if from_baseline or historical else len(attempts),
                    cached_from_prior_cohort=int(historical and not from_baseline),
                    cached_from_m22=int(from_baseline),fallbacks=int(last in retryable),
                    unjudged=int(last is not None),truncated=sum(a["finish_reason"]=="length" for a in attempts),
                    retries=len(attempts)-1,validation_retries=int(first=="schema_invalid"))
                if last is not None and last not in retryable:
                    self.fail(dict(kind=kind,slot=slot,error=last))
                self.check_fallback_budget((kind,))
        if last is None:
            return attempts[-1]["parsed"]
        return ({"discussed":[],"assumptions":[],"bet":None,"_fallback":True} if kind=="Q" else {"_fallback":True})


def objects(data):
    return {(g,q):c for g,items in data.items() for q,c in items.items()}


def design_inputs(group,project,calibration):
    m2=project/"chain-m2freeze-blind-20261127"
    m21=project/"chain-m21-reverify-20261127"
    v214=project/"chain-v214-20261127"
    if group=="old50":
        source=m2/"freeze_run"
        cases=objects(read(project/"chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json"))
        gold=read(project/"chain-v163-20261126/GOLD_v163.internal.json")
        roles={(r["group"],r["id"]):r for r in read(v214/"R0_ROSTER.json")}
        refreshed={tuple(r["scope"]):r["after"] for r in read(source/"DEVELOPMENT_REPLAY.json")["alignments"]}
        roles.update(refreshed)
        labels=read(calibration/"G_OLD50_FROZEN.json")
    else:
        source=m2/"blind_run" if group=="prior60" else m21/"blind50_run"
        manifest="BLIND_COHORT_MANIFEST.json" if group=="prior60" else "BLIND50_COHORT_MANIFEST.json"
        roster=read(source/manifest)["roster"]
        cases=objects(read(source/"INPUTS.internal.json"))
        gold=read(source/"GOLD.internal.json")
        roles_by_question={(r["group"],r["qid"]):r for r in read(source/"Q0_R0_ROSTER.json")}
        roles={(r["group"],r["trajectory_id"]):roles_by_question[r["group"],r["qid"]] for r in roster}
        labels=read(source/"G_LABELS.json")
    assert len(cases)==EXPECTED[group][0] and set(cases)==set(roles)
    for key,case in cases.items():
        entry=roles[key]
        assert entry["role_fallback"] is False
        case.update({k:entry[k] for k in ("conditions","answer_role","linked_roles","role_fallback")})
    cache={(tuple(r["scope"]),r["step"],r["fact_id"],r["key"]):r["label"] for r in labels}
    assert len(labels)==len(cache)
    return cases,gold,calibration/"archive"/group,cache


def archive_judge(case,archived):
    static={}
    for step in case["steps"]:
        sid=step["step"]
        old=archived[sid]["calls"]
        static[("T",f"{sid}/T")]=old["T"]
        for (i,d),receipt in zip(((i,d) for i,d in enumerate(step["docs"],1) if new_document(d)),
                                  old["D"],strict=True):
            assert str(d["doc"])==receipt["doc"]
            static[("D",f"{sid}/D{i}")]=receipt["raw"]
    return static


def run_batch(group,args,frozen,verify,*,offline=False):
    design=group in DESIGN
    assert not offline or (design and args.m22 is not None)
    target=args.root/group
    clients=[ReadOnlyR0()]*4 if verify or offline else clients_from(args)
    prior=getattr(args,"m22",None)
    m222=prior is not None
    p_frozen=prior/"design_p_cache/receipts/P" if design and m222 else None
    gate=M22Gateway(target,clients,frozen,not (verify or offline),{"P"} if design and m222 else STAGE1 if design else STAGE2,
                    p_root=args.root/"design_p_cache" if design else None,p_frozen=p_frozen)
    if design:
        cases,gold,source,cache=design_inputs(group,args.project,args.calibration)
        scopes=[(*key,v) for key in cases for v in "ab" if path_for(source,(*key,v)).is_file()]
        assert len(scopes)==EXPECTED[group][1]
    else:
        from m22_cohort import verify_seal
        roster=verify_seal(target)["roster"]
        cases=objects(read(target/"INPUTS.internal.json"))
        gold=read(target/"GOLD.internal.json")
        scopes=[(r["group"],r["trajectory_id"],v) for r in roster for v in ("ab" if r["stability"] else "a")]
        assert len(scopes)==62 and len(cases)==50
        roles=frame_blind(gate,frozen,roster,cases)
        if verify:
            assert read(target/"Q0_R0_ROSTER.json")==roles
        else:
            save(target/"Q0_R0_ROSTER.json",roles)
    ref={scope:reference_value(gold[scope[0]][scope[1]]) for scope in scopes}
    assert all(ref.values())
    rules={s:RuleSet(revised=True,behavioral=True,structural=True,m21=True,m22=True,m222=m222,
                    numeric_answer=numeric_reference(ref[s])) for s in scopes}
    reused=Counter()
    order=sorted(scopes,key=lambda scope:len(cases[scope[:2]]["steps"]),reverse=True)

    def chain(entry):
        index,scope=entry
        case=cases[scope[:2]]
        folder=Path(*(component(i) for i in scope))
        archived={r["step"]:r for r in rows(path_for(source,scope))} if design else None
        static=archive_judge(case,archived) if design else None
        if design and m222:
            frozen_q=rows(path_for(prior/group,scope))
            assert [r["step"] for r in frozen_q]==list(archived),scope
            for row in frozen_q:
                assert row["evidence"]==archived[row["step"]]["evidence"] and not row["calls"]["V"],scope
                static["Q",f"{row['step']}/Q"]=row["calls"]["Q"]
        def judge(kind,prompt,body,slot):
            assert kind!="V" and prompt==frozen[kind]
            if design and kind in (("T","D","Q") if m222 else ("T","D")):
                with gate.lock:
                    reused[kind]+=1
                return static[kind,slot]
            if kind=="P":
                return gate.p_call(body,index%4)
            assert "reference_answer" not in body
            return gate.call(folder,kind,body,slot,index%4)
        result=run_chain(case,judge,frozen,pool=documents,rules=rules[scope],reference=ref[scope],frozen_rows=archived)
        gate.done(scope[0])
        return scope,result

    with ThreadPoolExecutor(max_workers=36 if not verify else 5) as documents, ThreadPoolExecutor(
            max_workers=24 if not verify else 5) as trajectories:
        built=dict(trajectories.map(chain,enumerate(order)))
    built={s:built[s] for s in scopes}
    extras={s:expanded_g_pool(cases[s[:2]],ref[s],built[s]) for s in scopes}
    label_records=[]

    def label(jobs):
        if not design:
            out,returned=label_live(gate,cases,gold,jobs)
            label_records.extend(returned)
            return out
        _,keys=g_jobs(cases,gold,jobs)
        reused["G"]+=len(keys)
        return {k:cache[(*k,sig)]["answer_relation"] if cache[(*k,sig)] else None for k,sig in keys.items()}

    final=finish_pipeline(built,label,rules=rules,extra_g=extras,references=ref)
    gate.check_fallback_budget(gate.allowed,final=True)
    assert not any(gate.counts["V"].values()) and gate.outgoing["V"]==0
    seen_batch=set((target/"receipts").rglob("*.json"))
    for key in gate._p_occurrences:
        old=p_frozen/f"{key}.json" if p_frozen else None
        seen_batch.add(old if old is not None and old.is_file() else gate.p_root/"receipts/P"/f"{key}.json")
    assert gate.used==seen_batch
    if design:
        reused.update(Q0=len(cases),R0=len(cases))
        assert all(gate.counts[k]["calls"]==0 for k in ("Q0","R0","T","D","G","V"))
        if m222:
            assert gate.counts["Q"]["calls"]==0
        assert sum(map(len,final.values()))==EXPECTED[group][2]
    for scope,records in final.items():
        path=path_for(target,scope)
        if verify:
            assert rows(path)==records,path
        else:
            dump_rows(path,records)
    label_path=target/"G_LABELS.json"
    if not design:
        if verify:
            assert read(label_path)==label_records
        else:
            save(label_path,label_records)
    metrics=dict(chains=len(final),steps=sum(map(len,final.values())),counts=gate.counts,
                 static_reuse=reused,receipt_files=len(gate.used),unique_p=len(gate._p_occurrences),
                 p_occurrences=sum(gate._p_occurrences.values()))
    if verify:
        sealed=read(target/"ONLINE_SUMMARY.json")
        assert all(sealed[k]==v for k,v in metrics.items()),target
        save(target/"REPLAY.json",metrics|{"inconsistencies":0,"model_requests":0})
    else:
        metrics["elapsed_seconds"]=round(monotonic()-gate.begin,2)
        save(target/"ONLINE_SUMMARY.json",metrics)
    if offline:
        assert gate.outgoing.total()==0 and gate.counts["P"]["calls"]==0
        return frozenset(gate._p_occurrences)


def smoke(args,frozen):
    clients=clients_from(args)
    cond=[dict(id="c1",text="opened in 1998",role="museum"),dict(id="A",text="museum name",role="museum")]
    question="Which museum opened in 1998?"
    body=dict(question=question,conditions=cond,ledger={"premises":[]},current_step={"queries":["museum archive"]},
        thinking=[dict(id="N1",text="Orva Museum opened in 1998.")],submitted=[],evidence=[])
    p=dict(question=question,conditions=cond,reference_answer="Orva Museum",
           premise=dict(text="opened in 1986",terms=["1986"],kind="限制",context="an archive search"))
    tests=[("Q",body,valid_q),("P",p,valid_p),("Q",body,valid_q),
           ("P",p,valid_p),("Q",body,valid_q)]
    def run(entry):
        i,(kind,query,validate)=entry
        receipt=clients[i%4].complete(judge_request(frozen[kind],query,kind))
        return dict(kind=kind,replica=i%4,passed=call_error(receipt) is None and validate(receipt["parsed"]),
                    receipt=receipt)
    with ThreadPoolExecutor(max_workers=5) as pool:
        checks=list(pool.map(run,enumerate(tests)))
    save(args.root/"SMOKE.json",dict(expected=5,passed=sum(r["passed"] for r in checks),checks=checks))
    assert all(r["passed"] for r in checks)


def preflight(project,calibration,root,prior=None):
    if prior:
        p_files=list((prior/"design_p_cache/receipts/P").glob("*.json"))
        assert len(p_files)==392
        for path in p_files:
            p_record=read(path)
            assert p_record["kind"]=="P" and p_record["error"] is None
            last=p_record["attempts"][-1]
            assert premise_key(json.loads(last["request"]["messages"][1]["content"]))==path.stem
            assert call_error(last) is None and valid_p(last["parsed"])
    result={}
    for group in DESIGN:
        cases,gold,source,cache=design_inputs(group,project,calibration)
        scopes=[(*key,v) for key in cases for v in "ab" if path_for(source,(*key,v)).is_file()]
        assert len(scopes)==EXPECTED[group][1]
        requests=[]
        steps=0
        for scope in scopes:
            case=cases[scope[:2]]
            previous=rows(path_for(source,scope))
            assert [r["step"] for r in previous]==[r["step"] for r in case["steps"]]
            steps+=len(previous)
            archive_judge(case,{r["step"]:r for r in previous})
            if prior:
                indexed=rows(path_for(prior/group,scope))
                for old,frozen in zip(previous,indexed,strict=True):
                    assert old["step"]==frozen["step"] and old["evidence"]==frozen["evidence"] and not frozen["calls"]["V"]
                    assert isinstance(frozen["calls"]["Q"],dict)
            reference=reference_value(gold[scope[0]][scope[1]])
            assert reference
            extra=expanded_g_pool(case,reference,previous)
            for row in previous:
                for fact in [*(f for f in row["evidence"] if not f["old"]),*extra[row["step"]]]:
                    key=scope,row["step"],fact["id"]
                    requests.append(dict(key=key,scope=scope,step=row["step"],fact=fact))
        assert steps==EXPECTED[group][2]
        _,keys=g_jobs(cases,gold,requests)
        missing=[(k,sig) for k,sig in keys.items() if (*k,sig) not in cache]
        if missing:
            alternatives={k[:3] for k in cache}
            raise AssertionError((group,"missing frozen G",len(missing),len(keys),
                                  [(k,k in alternatives) for k,_ in missing[:4]]))
        unjudged=sum(cache[(*k,sig)] is None for k,sig in keys.items())
        assert unjudged==0,(group,"unjudged frozen G",unjudged)
        assert len(keys)==len(requests)
        result[group]={"trajectories":len(cases),"passes":len(scopes),"steps":steps,"frozen_g":len(keys)}
    save(root/"DESIGN_PREFLIGHT.json",result)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("smoke","check","preflight","stage1","replay1","stage2","replay2"))
    for path in ("root","project","calibration","service"):
        parser.add_argument("--"+path,required=True,type=Path)
    parser.add_argument("--m22",type=Path)
    args=parser.parse_args()
    frozen=check_manifest()
    if args.mode=="smoke":
        smoke(args,frozen)
    elif args.mode=="preflight":
        preflight(args.project,args.calibration,args.root,args.m22)
    elif args.mode!="check":
        if not args.mode.startswith("replay"):
            if args.m22 is not None:
                assert read(args.root/"READY.json")["models_ready"]==4
            else:
                assert read(args.root/"SMOKE.json")["passed"]==5
        for group in DESIGN if args.mode.endswith("1") else ("holdout50",):
            run_batch(group,args,frozen,args.mode.startswith("replay"))
