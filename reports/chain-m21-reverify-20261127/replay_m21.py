"""Replay the two development cohorts from fixed inputs and preserved Judge fields."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"code"))
from ledger_v201 import new_document, norm
from ledger_v21 import finish_pipeline, run_chain
from m2_run import prompts, path_for
from replay_v212 import rows
from rules_v212 import RuleSet, numeric_reference
from g_v201 import reference_value
from run_v201 import dump_rows, read, save
from run_v21 import g_jobs
from upstream_v214 import expanded_g_pool

M2=ROOT.parent/"chain-m2freeze-blind-20261127"
V214=ROOT.parent/"chain-v214-20261127"/"online_run"
INPUT_DEV=ROOT.parent/"chain-v201-v31fix-20261127"/"INPUTS_v163_v31fix.internal.json"
GOLD_DEV=ROOT.parent/"chain-v163-20261126"/"GOLD_v163.internal.json"
M2_RESULTS=ROOT/"dev_replay"


def objects(value):
    return {(g,k):v for g,by in value.items() for k,v in by.items()}


def case_material(group):
    if group=="old50":
        roles={(r["group"],r["id"]):r for r in read(V214/"R0_ROSTER.json")}
        refreshed=read(M2/"freeze_run/DEVELOPMENT_REPLAY.json")["alignments"]
        for r in refreshed:
            roles[tuple(r["scope"])]=r["after"]
        cases=objects(read(INPUT_DEV))
        source=M2/"freeze_run"
        gold=read(GOLD_DEV)
        overrides={tuple(r["scope"]) for r in refreshed}
        labels=[r for r in read(V214/"G_LABELS.json") if tuple(r["scope"][:2]) not in overrides]
        labels+=read(M2_RESULTS/"G_ALIGN_SOURCE.json")
    else:
        roles={(r["group"],r["qid"]):r for r in read(M2/"blind_run/Q0_R0_ROSTER.json")}
        source=M2/"blind_run"
        cases=objects(read(source/"INPUTS.internal.json"))
        roster=read(source/"BLIND_COHORT_MANIFEST.json")["roster"]
        roles={(r["group"],r["trajectory_id"]):roles[r["group"],r["qid"]] for r in roster}
        gold=read(source/"GOLD.internal.json")
        labels=read(source/"G_LABELS.json")
    assert len(roles)==len(cases)==(50 if group=="old50" else 60)
    for key,case in cases.items():
        entry=roles[key]
        assert not entry["role_fallback"]
        case.update({k:entry[k] for k in ("conditions","answer_role","linked_roles","role_fallback")})
    cache={(tuple(r["scope"]),r["step"],r["fact_id"],r["key"]):
           r["label"]["answer_relation"] if r["label"] else None for r in labels}
    assert len(labels)==len(cache)
    return cases,source,gold,cache


def fixed_judge(case, archived, counts):
    table={}
    for step in case["steps"]:
        sid=step["step"]
        old=archived[sid]
        d_calls=old["calls"]["D"]
        new=[(n,d) for n,d in enumerate(step["docs"],1) if new_document(d)]
        for (i,d),event in zip(new,d_calls,strict=True):
            assert str(d["doc"])==event["doc"]
            table[(sid,f"D{i}")]=event["raw"]
        table[(sid,"T")]=old["calls"]["T"]
        table[(sid,"Q")]=old["calls"]["Q"]

    def judge(kind,prompt,body,slot):
        raw_step,index=slot.split("/")
        step=int(raw_step)
        counts[kind]+=1
        if kind=="V":
            group=[v for v in archived[step]["calls"]["V"] if norm(v["object"])==norm(body["object"])]
            assert len(group)==1,("V object not uniquely available in fixed receipts",slot,body["object"])
            raw=group[0]["raw"]
        else:
            raw=table[step,index]
        assert isinstance(raw,dict),(kind,slot)
        return raw
    return judge


def run_replay(group, *, verify=False):
    cases,root,gold,labels=case_material(group)
    scopes=[(*key,v) for key in cases for v in "ab" if path_for(root,(*key,v)).is_file()]
    assert len(scopes)==(100 if group=="old50" else 78)
    frozen=prompts()

    def one(scope):
        archived={a["step"]:a for a in rows(path_for(root,scope))}
        case=cases[scope[:2]]
        counts=Counter()
        policy=RuleSet(revised=True,behavioral=True,structural=True,m21=True)
        try:
            decisions=run_chain(case,fixed_judge(case,archived,counts),frozen,pool=documents,
                                rules=policy,frozen_rows=archived)
        except Exception as err:
            raise RuntimeError(f"Unable to replay {scope}") from err
        return scope,decisions,counts

    with ThreadPoolExecutor(max_workers=12) as documents, ThreadPoolExecutor(max_workers=8) as pool:
        result=list(pool.map(one,scopes))
    built={scope:chain for scope,chain,_ in result}
    reference={s:reference_value(gold[s[0]][s[1]]) for s in scopes}
    policy={s:RuleSet(revised=True,behavioral=True,structural=True,m21=True,numeric_answer=numeric_reference(ref))
            for s,ref in reference.items()}
    extras={s:expanded_g_pool(cases[s[:2]],reference[s],built[s]) for s in scopes}

    def fixed_labels(jobs):
        _,keys=g_jobs(cases,gold,jobs)
        return {k:labels[(*k,sig)] for k,sig in keys.items()}

    output=finish_pipeline(built,fixed_labels,rules=policy,extra_g=extras)
    out=M2_RESULTS/group
    for scope,chain in output.items():
        path=path_for(out,scope)
        if verify:
            assert rows(path)==chain,path
        else:
            dump_rows(path,chain)
    counts=sum((used for _,_,used in result),Counter())
    receipt=dict(chains=len(output),steps=sum(map(len,output.values())),model_requests=0,
                 fixed_receipts=dict(counts),inconsistencies=0 if verify else None)
    save(out/"REPLAY.json",receipt)
    print(group,json.dumps(receipt))


if __name__=="__main__":
    for g in ("old50","prior60"):
        run_replay(g)
        run_replay(g,verify=True)
