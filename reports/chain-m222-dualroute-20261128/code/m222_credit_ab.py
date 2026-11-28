"""Compare the two projections without importing or changing the training loop."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import random
from statistics import mean

import credit_v22 as credit
from g_v201 import reference_value
from ledger_v201 import key, phrase_in
from m21_metrics import score_ruler
from m22_design_gate import bootstrap, classifications, complete_rows
from m22_runner import DESIGN, design_inputs
from m2_cohort import DSW_RUN, question_hash
from m2_run import path_for
from replay_v212 import rows
from route_a import budgets, effective_outcome, project, segment_text
from rules_m22 import aliases
from rules_v212 import name_match
from run_v201 import read, save

PARAMS=credit.PARAMS|{"gate_two_pass":False,"eps_x":.25,"privileged":True}


def frozen_outcomes(project_root,calibration):
    axes=rows(calibration/"STAGE_TABLE.internal.jsonl")
    v31={}
    for entry in axes:
        tid=entry["trajectory_id"]
        assert v31.setdefault(tid,entry["original"])==entry["original"]
    old={("V31",t):v for t,v in v31.items()}
    for batch,relative in (
        ("prior60","chain-m2freeze-blind-20261127/blind_run/BLIND_COHORT_MANIFEST.json"),
        ("dev50_new","chain-m21-reverify-20261127/blind50_run/BLIND50_COHORT_MANIFEST.json")):
        yield batch,{(r["group"],r["trajectory_id"]):r["outcome"] for r in read(project_root/relative)["roster"]}
    yield "old50",old


def original_outcome(scope,source,ref,frozen):
    if scope in frozen:
        return frozen[scope],"archived_grade"
    if scope[0]=="DSW7":
        record=read(DSW_RUN/"verdicts"/(scope[1]+".json"))
        assert record["run_id"]==scope[1]
        return "C" if record["correct"] else "W","archived_grade"
    final=next((segment_text(s["answer"]) for s in reversed(source["steps"]) if s.get("answer")),
               source.get("final_answer","") or "")
    # BCP10/SAGE7 reader fixtures do not carry a unified outcome field.
    match=any(key(alias) and phrase_in(alias,final) for alias in aliases(ref))
    return ("C" if match else "W" if final else "N"),"frozen_answer_match"


def credit_inputs(source,chain,outcome,route):
    projected=project(source,chain,outcome,route)
    records=[]
    derived=[]
    tokens={}
    executions={}
    facts={}
    final=effective_outcome(source,outcome)
    for raw,row,scored in zip(source["steps"],chain,projected,strict=True):
        step=row["step"]
        extracted=[]
        for f in [*row["facts"],*row["unheeded"]]:
            if f["id"] in facts:
                continue
            facts[f["id"]]=f
            conditions=[dict(id=x["id"],effect="冲突" if x["effect"]=="否定" else "支持")
                        for x in f.get("conditions",[]) if x["effect"] in ("支持","否定")]
            if not conditions and f.get("source")=="答案句直扫":
                conditions=[dict(id="A",effect="支持")]
            extracted.append(dict(key=f["id"],about=f["object"],conditions=conditions,strength="直接"))
        evidence={f["eid"]:f["id"] for f in row["evidence"]}
        adopted={evidence[i] for d in row["q_verified"]["discussed"] if d["action"]=="采纳"
                 for i in d["evidence_ids"] if i in evidence}
        records.append(dict(query=row["intent"]["queries"],targets=row["intent"]["targets"],evidence=extracted,
                            verdicts={i:"采纳" for i in sorted(adopted)},earlier_adopted=[]))
        view={c["condition"]:("✔",None,True) for c in row["ledger_after"]["confirmed"]
              if name_match(c["object"],row["bet"])}
        excluded=[]
        for s in scored["signals"]:
            if s["rule"]=="P3":
                excluded.append(dict(object=s["object"],basis="条件",valid="成立"))
            if s["mechanism"]=="无效排除" and s["rule"] not in ("排除正确答案","G-命中答案"):
                excluded.append(dict(object=s["object"],basis="题外",valid="不成立"))
        labels=set(scored["mechanisms"])
        derived.append(dict(labels=sorted(labels),excluded_now=excluded,chain={"answer":row["bet"]},
                            missed=[f["id"] for f in row["unheeded"]] if route=="B" else [],
                            position=["已够还查"] if "该交没交" in labels else [],view=view))
        action_chars=len(" ".join(raw.get("query",[])))+len(segment_text(raw.get("after")))+len(segment_text(raw.get("before")))
        tokens[step]=int(raw["n_gen"]) if "n_gen" in raw else max(1,action_chars//4)
        executions[step]=len(raw.get("query",[]))
        if scored["role"]=="F":
            tokens[step]=tokens[step]+max(1,len(segment_text(raw.get("answer")))//4)
    return projected,records,derived,tokens,executions,final


def trajectory(source,chain,outcome,route):
    projected,records,derived,tokens,executions,final=credit_inputs(source,chain,outcome,route)
    conds=[c["id"] for c in source["conditions"]]
    weights=credit.condition_weights(conds)
    unit,positive,negative,_=credit.extract_events(records,derived,conds,final,False,
                                                    params=PARAMS)
    roles={r["step"]:r["role"] for r in projected}
    exclusion_size=PARAMS["eta_p"]*weights.get("A",.5)
    for r in projected:
        n=r["step"]
        if any(s["rule"] in ("排除正确答案","G-命中答案") for s in r["signals"]):
            negative[n].append((exclusion_size,"排除正确答案"))
        elif "无效排除" in r["mechanisms"] and not any(tag.startswith("无效排除") for _,tag in negative[n]):
            negative[n].append((PARAMS["eps_x"]*exclusion_size,"无效排除"))
        if "该交没交" in r["mechanisms"]:
            negative[n]=[(w,k) for w,k in negative[n] if "已够还查" not in k]
    # The feature projection defines roles. v2.2 supplies event sizes,
    # reward, LOO and capped allocation. Unmapped progress uses its small event budget.
    natural,weight=credit.assign_roles(unit,positive,negative,final["Y"],params=PARAMS)
    e={}
    for n in unit:
        role=roles[n]
        events=positive[n] if role=="C" else negative[n]
        fallback=PARAMS["eps_x"]*exclusion_size
        if role=="R":
            fallback=PARAMS["lam"]
        e[n]=(weight[n] if natural[n]==role and weight[n]>0 else sum(x for x,_ in events) or fallback
              ) if role in ("R","C") else 0.0
    waste=PARAMS["lam"]*sum(any(t.startswith("浪费") for _,t in negative[n]) for n in unit)
    horizon,_=budgets(source)
    params=PARAMS|{"H":horizon}
    reward,info=credit.trajectory_reward(records,derived,conds,final,waste,params=params,exec_counts=executions)
    return dict(units=unit,nu=credit.token_shares(unit,tokens),roles=roles,weights=e,U=reward,outcome=final,
                info=info,params=params)


def rate_ci(data):
    clusters=defaultdict(list)
    for tid,sub,role in data:
        clusters[tid].append((sub,role))
    names=sorted(clusters)
    rng=random.Random(0)
    dist={"C":[],"R":[]}
    def diff(sample):
        counts=Counter(x for t in sample for x in clusters[t])
        n={sub:sum(counts[sub,r] for r in ("C","K","R","F")) for sub in ("重做","绕过")}
        if not all(n.values()):
            return
        dist["C"].append(100*(counts["重做","C"]/n["重做"]-counts["绕过","C"]/n["绕过"]))
        dist["R"].append(100*(counts["绕过","R"]/n["绕过"]-counts["重做","R"]/n["重做"]))
    diff(names)
    value={r:dist[r].pop() for r in "CR"}
    for _ in range(2000):
        diff([rng.choice(names) for _ in names])
    for k,v in dist.items():
        v.sort()
        value[k]={"gap_pp":value[k],"ci95_pp":[v[int(.025*len(v))],v[int(.975*len(v))-1]]}
    return value


def calculate(work,project_root,calibration):
    outcomes=dict(frozen_outcomes(project_root,calibration))
    full={}
    indices=defaultdict(list)
    origin=Counter()
    refused=Counter()
    for batch in DESIGN:
        cases,gold,_,_=design_inputs(batch,project_root,calibration)
        for scope,source in cases.items():
            chain=rows(path_for(work/batch,(*scope,"a")))
            ref=reference_value(gold[scope[0]][scope[1]])
            opinion,provenance=original_outcome(scope,source,ref,outcomes[batch])
            origin[provenance]+=1
            refused[scope[0]]+=effective_outcome(source,opinion)["refusal"]
            ident=(batch,*scope)
            group="BCP" if scope[0] in ("V31","BCP10","BCP") else scope[0].removesuffix("7")
            indices[group,question_hash(source["question"])].append(ident)
            full[ident]=(source,chain,opinion)
    assert len(full)==160
    root=complete_rows(work/"old50")
    sealed=classifications(calibration/"FINAL_ANNOTATIONS.jsonl",root)
    official_axes=rows(calibration/"STAGE_TABLE.internal.jsonl")
    matched=[(r["trajectory_id"],r["steps"][0],r["subtype"]) for r in official_axes
             if r["class"]=="A" and r["subtype"] in ("重做","绕过")]
    assert len(matched)==68
    both={}
    for route in "AB":
        features={k:trajectory(*v,route) for k,v in full.items()}
        scored={}
        for ids in indices.values():
            advantages=credit.loo_advantages([features[k]["U"] for k in ids])
            for ident,adv in zip(ids,advantages,strict=True):
                f=features[ident]
                scored[ident]=credit.allocate(f["units"],f["nu"],adv,f["roles"],f["weights"],f["params"])[0]
        def advantages(ids,correct):
            a=[value for i in ids if bool(features[i]["outcome"]["Y"])==correct
               for value in scored[i].values()]
            return {"steps":len(a),"mean":mean(a) if a else None}
        all_multi=[k for ids in indices.values() if len(ids)>1 for k in ids]
        within=[]
        for ids in indices.values():
            if len(ids)<2:
                continue
            a={role:[v for i in ids for n,v in scored[i].items() if features[i]["roles"][n]==role] for role in "RC"}
            if all(a.values()):
                within.append(mean(a["R"])-mean(a["C"]))
        projections={key:project(c,r,answer,route) for key,(c,r,answer) in full.items() if key[1]=="V31"}
        def vrole(tid,n):
            r=projections["old50","V31",tid][n-1]
            assert r["step"]==n
            return score_ruler.role(r["mechanisms"]) if route=="B" else r["role"]
        tiers={}
        for mode,axes in sealed.items():
            model={}
            for label in sorted({name for _,_,name in axes}):
                data=[(tid,n,vrole(tid,n),scored["old50","V31",tid][n]) for tid,n,v in axes if v==label]
                model[label]=dict(steps=len(data),mean_advantage=mean(x[3] for x in data))
                for role in "RC":
                    interval=bootstrap([(t,r==role,r==role) for t,n,r,v in data])
                    model[label][role]=dict(count=interval["after"],rate=interval["after"]/len(data),ci95=interval["after_ci"])
            tiers[mode]=model
        both[route]=dict(
            mean_all={status:advantages(full,s) for status,s in (("C",True),("W_or_N",False))},
            mean_multitrajectory_groups={status:advantages(all_multi,s) for status,s in (("C",True),("W_or_N",False))},
            within_question_r_minus_c={"groups":len(within),"mean":mean(within) if within else None},
            v31=dict(tiers=tiers,**rate_ci([(t,sub,vrole(t,n)) for t,n,sub in matched])))
    return dict(routes=both,count=160,group_sizes=dict(Counter(map(len,indices.values()))),
                outcome_provenance=dict(origin),refusals=dict(refused),params=PARAMS,
                token_weight_method="archived n_gen where present; otherwise chars // 4 for actor text and query",
                projection_note="M2.2.2 projections define roles; v2.2 reward/LOO/capped allocation. Unmapped progress uses the small exclusion budget; unmapped negative responsibility uses the default waste size.")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for arg in ("work","project","calibration","output"):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    score_ruler.STAGES=str(a.calibration/"STAGE_TABLE.internal.jsonl")
    save(a.output,calculate(a.work,a.project,a.calibration))
