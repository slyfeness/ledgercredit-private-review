"""Local CPU replay of already acquired v21.1 outputs. No model or service client."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

from g_v201 import reference_value
from ledger_v201 import new_document
from ledger_v21 import finish_pipeline, run_chain
from rules_v212 import RuleSet, name_match, numeric_reference
from run_v201 import component, dump_rows, read, save, split_groups, validate_case

FIXED_INPUT = "09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"
GROUPS = {"BCP10":(10,106),"SAGE7":(7,59),"DSW7":(7,74),"V31":(26,324)}
VARIANTS = {"V0":None,"V1":RuleSet(),"V2":RuleSet(wider_o1=True),"V3":RuleSet(repeat_window=True)}
UNKNOWN_V = {"actually_rejected":None,"verdict":"说不清","in_question":None,"_fallback":True}


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def digest(value):
    return sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf8")).hexdigest()


class FrozenChain:
    """Index the raw call outputs already persisted in the verified v21.1 final rows."""
    def __init__(self,scope,steps,baseline):
        self.scope=scope
        self.rows={r["step"]:r for r in baseline}
        self.calls={}
        self.prior_inputs={}
        self.exclusions={}
        for step,row in zip(steps,baseline,strict=True):
            number=step["step"]
            assert number==row["step"]
            calls=row["calls"]
            if calls["T"] is not None:
                self.calls[f"{number}/T"]=calls["T"]
            if not row["audit"]["q_skipped_empty_step"]:
                self.calls[f"{number}/Q"]=row["q_raw"]
            docs=[(i,d) for i,d in enumerate(step["docs"],1) if new_document(d)]
            for (i,document),call in zip(docs,calls["D"],strict=True):
                assert str(document["doc"])==call["doc"]
                self.calls[f"{number}/D{i}"]=call["raw"]
            self.exclusions[number]=calls["V"]
        assert all(isinstance(raw,dict) for raw in self.calls.values())

    def replay(self,case,prompts,workers,rules):
        used=set()
        used_v=set()
        counts=Counter()
        missing=[]
        changed_steps=[]

        def judge(kind,prompt,body,slot):
            assert prompt==prompts[kind]
            if kind=="V":
                step=int(slot.split("/")[0])
                options=[(i,v) for i,v in enumerate(self.exclusions[step]) if (step,i) not in used_v]
                exact=[(i,v) for i,v in options if v["object"]==body["object"]]
                matches=exact or [(i,v) for i,v in options if name_match(v["object"],body["object"])]
                counts["V"]+=1
                if len(matches)==1:
                    i,v=matches[0]
                    used_v.add((step,i))
                    counts["V_reused"]+=1
                    return v["raw"]
                assert rules is not None,(self.scope,step,body["object"])
                missing.append(dict(scope=self.scope,step=step,object=body["object"],
                                    reason="ambiguous_match" if len(matches)>1 else "no_receipt"))
                return UNKNOWN_V.copy()
            sig=digest(body)
            if rules is None:
                self.prior_inputs[slot]=sig
            elif kind=="Q":
                if self.prior_inputs[slot]!=sig:
                    changed_steps.append(int(slot.split("/")[0]))
            else:
                assert self.prior_inputs[slot]==sig,(self.scope,slot,kind)
            used.add(slot)
            counts[kind]+=1
            return self.calls[slot]

        result=run_chain(case,judge,prompts,pool=workers,rules=rules,
                         frozen_rows=self.rows if rules is not None else None)
        assert used==self.calls.keys(),self.scope
        assert all(r["evidence"]==self.rows[r["step"]]["evidence"] for r in result),self.scope
        if rules is None:
            assert len(used_v)==sum(map(len,self.exclusions.values())),self.scope
        counts.update(Q_changed=len(changed_steps),V_missing=len(missing))
        return result,counts,missing


def setup(args):
    if sha256(args.input.read_bytes()).hexdigest()!=FIXED_INPUT:
        raise ValueError("Frozen v31fix input SHA-256 mismatch.")
    root=args.prior/"v211_run"
    replay=read(root/"REPLAY.json")
    assert (replay["chains"],replay["steps"],replay["inconsistencies"])==(100,1126,0)
    assert replay["input_sha256"]==FIXED_INPUT and replay["fallbacks"]==[]
    roster={(r["group"],r["id"]):r for r in read(root/"R0_ROSTER.json")}
    inputs=split_groups(read(args.input))
    assert set(inputs)==set(GROUPS) and len(roster)==50
    gold=read(args.gold)
    prompts={}
    for kind,expected in replay["prompt_sha256"].items():
        data=(args.prior/"reference"/f"prompt_v21_{kind}.txt").read_bytes()
        assert sha256(data).hexdigest()==expected,kind
        prompts[kind]=data.decode("utf8")
    cases={}
    archive={}
    for group,items in inputs.items():
        for query,src in items.items():
            scope=(group,query)
            case=validate_case(src,group,query,args.conditions)
            frozen=roster[scope]
            no_roles=[{k:v for k,v in c.items() if k!="role"} for c in frozen["conditions"]]
            assert no_roles==[{k:v for k,v in c.items() if k!="role"} for c in case["conditions"]],scope
            case.update({k:frozen[k] for k in ("conditions","answer_role","linked_roles","role_fallback")})
            numeric=numeric_reference(reference_value(gold.get(group,{}).get(query)))
            cases[scope]=(case,numeric)
            for mode in "ab":
                path=root/"results"/component(group)/component(query)/f"{mode}.jsonl"
                key=(*scope,mode)
                archive[key]=FrozenChain(key,case["steps"],rows(path))
        assert (len(items),sum(len(src["steps"]) for src in items.values()))==GROUPS[group]
    assert {s[:2] for s in archive}==set(roster) and len(archive)==100
    labels={(tuple(e["scope"]),e["step"],e["fact_id"]):e["label"]["answer_relation"]
            for e in rows(root/"G_LABELS.jsonl")}
    assert len(labels)==read(root/"G_SUMMARY.json")["facts"]==1094
    return cases,archive,labels,prompts


def run(args):
    start=monotonic()
    cases,archive,labels,prompts=setup(args)
    summary={}
    with ThreadPoolExecutor(max_workers=1) as workers:
        for variant,policy in VARIANTS.items():
            began=monotonic()
            chains={}
            policies={}
            by_group={g:Counter() for g in GROUPS}
            misses=[]
            for scope,frozen in archive.items():
                case,numeric=cases[scope[:2]]
                rules=replace(policy,numeric_answer=numeric) if policy is not None else None
                policies[scope]=rules
                chain,counts,missing=frozen.replay(case,prompts,workers,rules)
                by_group[scope[0]].update(counts)
                misses.extend(missing)
                chains[scope]=chain

            def frozen_g(jobs):
                keys={j["key"] for j in jobs}
                assert len(jobs)==len(keys) and keys==labels.keys()
                return labels

            final=finish_pipeline(chains,frozen_g,rules=policies)
            assert len(final)==100 and sum(map(len,final.values()))==1126
            for (group,query,mode),result in final.items():
                if variant=="V0":
                    assert result==list(archive[group,query,mode].rows.values()),(group,query,mode)
                path=args.out/variant/"results"/component(group)/component(query)/f"{mode}.jsonl"
                dump_rows(path,result)
            info=dict(chains=len(final),steps=sum(map(len,final.values())),counts=by_group,
                      v_missing_examples=misses,seconds=round(monotonic()-began,3))
            summary[variant]=info
            print(variant,json.dumps({"seconds":info["seconds"],"Q_changed":sum(x["Q_changed"] for x in by_group.values()),
                "V_missing":len(misses)},ensure_ascii=False),flush=True)
    save(args.out/"REPLAY_SUMMARY.json",dict(variants=summary,seconds=round(monotonic()-start,3),
        input_sha256=FIXED_INPUT,model_requests=0,source_controls="v21.1",g_instances=len(labels)))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("input","prior","conditions","gold","out"):
        p.add_argument("--"+name,type=Path,required=True)
    run(p.parse_args())
