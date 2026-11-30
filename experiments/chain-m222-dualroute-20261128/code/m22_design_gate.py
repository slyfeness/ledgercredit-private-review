"""Gate the design evaluation with the unmodified official scorer."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import random
import re
from argparse import ArgumentParser

from m22_runner import DESIGN, EXPECTED, ROOT, check_manifest
from m21_metrics import score_ruler
from replay_v212 import rows
from report_v212 import headline
from run_v201 import read, save

TIERS=("可省","循环型","必需型","混合单列","边界单列","交卷步单列")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def complete_rows(base):
    return {(p.parent.parent.name,p.parent.name,p.stem):rows(p)
            for p in sorted((base/"V1"/"results").glob("*/*/*.jsonl"))}


def classifications(annotations,old50):
    mapped=read(ROOT/"V31_THREE_TIER_MAP.json")
    assert digest(annotations)==mapped["source_annotations_sha256"]
    assert digest(ROOT/"V31_A_LABEL_INVENTORY.md")==mapped["inventory_md_sha256"]
    assert digest(ROOT/"V31_A_LABEL_INVENTORY.json")==mapped["inventory_json_sha256"]
    entries={(x["trajectory_id"],x["stage_id"]):x for x in rows(annotations)
             if x["class"]=="A" and x["subtype"] in {"重做","绕过"}}
    aligned={(x["trajectory_id"],x["stage_id"]):x for x in rows(Path(score_ruler.STAGES))
             if x["class"]=="A" and x["subtype"] in {"重做","绕过"}}
    assert set(aligned)==set(entries) and len(entries)==68
    counts=Counter(x["subtype"] for x in entries.values())
    assert counts=={"重做":45,"绕过":23}
    origin={(trace,r["step"]):r for (g,trace,v),chain in old50.items() if g=="V31" and v=="a" for r in chain}
    variants={"main":{},**{k:v["mechanism_overrides"] for k,v in mapped["sensitivity_variants"].items()}}
    out={}
    for name,changes in variants.items():
        unknown=set(changes)-mapped["mechanism_tiers"].keys()
        assert not unknown
        tiers=mapped["mechanism_tiers"]|changes
        data=[]
        for key,row in entries.items():
            axis=aligned[key]
            assert row["subtype"]==axis["subtype"] and axis["steps"]
            tid=key[0]
            step=axis["steps"][0]
            if row["subtype"]=="绕过":
                kind="可省"
            elif origin[tid,step]["next_move"]["type"]=="submit_answer":
                kind="交卷步单列"
            else:
                tags={tiers[x["label"]] for x in row["mechanisms"]}|{
                      mapped["function_tiers"][x["label"]] for x in row["functions"]}
                kind=("混合单列" if "essential" in tags and "negative" in tags else "必需型" if "essential" in tags
                      else "循环型" if "negative" in tags else "边界单列")
            data.append((tid,step,kind))
        assert len(data)==68 and len({(tid,step) for tid,step,_ in data})==68
        out[name]=data
    return out


def bootstrap(records):
    groups=defaultdict(list)
    for trace,before,after in records:
        groups[trace].append((before,after))
    clusters=list(groups.values())
    rng=random.Random(20261128)
    one,two,gap=[],[],[]
    for _ in range(2000):
        sample=[pair for c in rng.choices(clusters,k=len(clusters)) for pair in c]
        if not sample:
            continue
        n=len(sample)
        a=100*sum(x for x,_ in sample)/n
        b=100*sum(y for _,y in sample)/n
        one.append(a)
        two.append(b)
        gap.append(b-a)

    def ci(values):
        s=sorted(values)
        return [s[50],s[1949]] if s else None

    return dict(trajectories=len(groups),steps=len(records),
                before=sum(x for _,x,_ in records),after=sum(y for _,_,y in records),
                before_ci=ci(one),after_ci=ci(two),gap_ci=ci(gap))


def v31_tiers(before,after):
    src=ROOT.parent/"chain-generality-v16-20261126/found/V31/FINAL_ANNOTATIONS.jsonl"
    grouped=classifications(src,before)
    index=[{(q,r["step"]):score_ruler.role(r["mechanisms"])=="R"
            for (g,q,v),chain in batch.items() if g=="V31" and v=="a" for r in chain} for batch in (before,after)]
    return {mode:{tier:bootstrap([(tid,index[0][tid,step],index[1][tid,step]) for tid,step,name in lines if tier==name])
                  for tier in TIERS} for mode,lines in grouped.items()}


def parse_legacy(output):
    summary=headline(output)
    redo=re.search(r"重做 (\d+) 步[^\n]+ R (\d+)（",output)
    skip=re.search(r"绕过 (\d+) 步[^\n]+ R (\d+)（",output)
    c=re.search(r"C 差[^\n]+区间 (\[-?\d+, -?\d+\])",output)
    return dict(ideal=summary[0],holdout=summary[1],flips=int(summary[2]),stable=summary[3],
                skip=[int(skip[2]),int(skip[1])],redo=[int(redo[2]),int(redo[1])],
                r_ci=json.loads(summary[-1]),c_ci=json.loads(c[1]))


def counts_cell(r,k):
    n=r[k]
    d=r["steps"]
    if not d:
        return "0/0"
    return f"{n}/{d}（{n/d:.2%}）"+f"，95% 区间 [{r[k+'_ci'][0]:.2f}%, {r[k+'_ci'][1]:.2f}%]"


def selected_rows(data,entries):
    return [step for item in entries for step in data[item["group"],item["trajectory_id"]]]


def totals(records):
    c=Counter(m for r in records for m in r["mechanisms"])
    c.update(score_ruler.role(r["mechanisms"]) for r in records)
    return c,len(records)


def outcomes(data,roster):
    sections=[]
    for success in (True,False):
        reg=selected_rows(data,[r for r in roster if (r["outcome"]=="C")==success])
        counters,n=totals(reg)
        assert n
        sections.append(dict(steps=n,R=counters["R"],wrong_stick=counters["知错不改"]))
    return dict(correct=sections[0],failed=sections[1],r_gap=sections[1]["R"]/sections[1]["steps"]-
                sections[0]["R"]/sections[0]["steps"],
                wrong_gap=sections[1]["wrong_stick"]/sections[1]["steps"]-
                          sections[0]["wrong_stick"]/sections[0]["steps"])


def fmt(n,d):
    return f"{n}/{d}（{n/d:.2%}）" if d else "∅"


def legacy_intervals_unrounded(dev):
    """Reproduce the official bootstrap draw and retain precision before display rounding."""
    counts=defaultdict(Counter)
    for s in rows(Path(score_ruler.STAGES)):
        if s["class"]!="A" or s["subtype"] not in {"重做","绕过"}:
            continue
        trace,kind=s["trajectory_id"],s["subtype"]
        turn=next(r for r in dev["V31",trace,"a"] if r["step"]==s["steps"][0])
        answer=score_ruler.role(turn["mechanisms"])
        counts[trace][kind]+=1
        counts[trace][kind,answer]+=1
    names=sorted(counts)
    rng=random.Random(0)
    data=[[],[]]
    for _ in range(2000):
        bucket=Counter()
        for _ in names:
            bucket.update(counts[rng.choice(names)])
        a,b=bucket["重做"],bucket["绕过"]
        if a and b:
            data[0].append(100*(bucket["绕过","R"]/b-bucket["重做","R"]/a))
            data[1].append(100*(bucket["重做","C"]/a-bucket["绕过","C"]/b))
    out={}
    for name,values in zip(("R","C"),data,strict=True):
        values.sort()
        out[name]=[values[int(.025*len(values))],values[int(.975*len(values))-1]]
    return out


def main(work,calibration,dual=False):
    check_manifest()
    score_ruler.IDEAL=str(calibration/"ideal")+"/"
    score_ruler.STAGES=str(calibration/"STAGE_TABLE.internal.jsonl")
    old50=complete_rows(work/"old50")
    assert len(old50)==100 and sum(map(len,old50.values()))==1126
    static={}
    for g in DESIGN:
        r=read(work/g/"REPLAY.json")
        assert r["inconsistencies"]==r["model_requests"]==0
        assert (r["chains"],r["steps"])==EXPECTED[g][1:]
        assert all(r["counts"][key].get("calls",0)==0 for key in ("Q0","R0","T","D","G","V"))
        assert set(r["static_reuse"])=={"Q0","R0","T","D","G"}|({"Q"} if dual else set())
        if dual:
            assert read(work/g/"REPLAY_ROUND1.json")==r and r["counts"]["Q"].get("calls",0)==0
        static[g]=r
    out=StringIO()
    with redirect_stdout(out):
        score_ruler.ideal(str(work/"old50/V1"),"v21")
        score_ruler.v31(str(work/"old50/V1"),"v21")
    txt=out.getvalue()
    frozen=parse_legacy(txt)
    unrounded=legacy_intervals_unrounded(old50)
    source=calibration/"FINAL_ANNOTATIONS.jsonl"
    buckets=classifications(source,old50)
    index={(q,r["step"]):score_ruler.role(r["mechanisms"])
           for (g,q,v),chain in old50.items() if g=="V31" and v=="a" for r in chain}
    tiers={}
    for mode,entries in buckets.items():
        tiers[mode]={}
        for tier in TIERS:
            sample=[(tid,index[tid,step]=="R",index[tid,step]=="R") for tid,step,name in entries if name==tier]
            result=bootstrap(sample)
            tiers[mode][tier]=dict(count=result["after"],steps=result["steps"],ci=result["after_ci"])
    n,d=map(int,frozen["ideal"].split("/"))
    gates=dict(ideal_roles=n>=80 and d==106,ideal_cr_flips=frozen["flips"]<=3,
               v31_c_95ci_lower=unrounded["C"][0]>=10)
    if dual:
        gates.pop("ideal_roles")
        gates["replay_inconsistencies_zero"]=all(r["inconsistencies"]==0 for r in static.values())
        gates["v_calls_zero"]=all(r["counts"]["V"].get("calls",0)==0 for r in static.values())
        totals=[r["counts"]["P"] for r in static.values()]
        fallbacks=sum(x.get("fallbacks",0) for x in totals)
        logical=sum(x.get("logical",0) for x in totals)
        gates["fallback_below_half_percent"]=not fallbacks or fallbacks*200<logical
    report=dict(passed=all(gates.values()),gates=gates,official=frozen,unrounded=unrounded,tiers=tiers,
                stage1_replay=static,replay_rounds=2 if dual else 1)
    (work/"SCORE_RULER.txt").write_text(txt,encoding="utf8")
    save(work/"STAGE1_GATE.json",report)
    print(txt,end="")
    print("Stage 1 quality gate:",report["passed"],flush=True)
    return report["passed"]


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("calibration",type=Path)
    p.add_argument("--dual",action="store_true")
    a=p.parse_args()
    raise SystemExit(0 if main(a.work,a.calibration,a.dual) else 12)


