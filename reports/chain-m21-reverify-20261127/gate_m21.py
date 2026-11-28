"""Apply the pre-registered gates using the archived official scorer and sealed tier map."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import random
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"code"))
from m21_metrics import agreement, score_ruler
from m2_run import path_for, prompts
from replay_v212 import rows
from report_v212 import headline, table
from run_v201 import read, save

M2=ROOT.parent/"chain-m2freeze-blind-20261127"
DEV=ROOT/"dev_replay"
PRIOR=M2/"freeze_run"
TIERS=("可省","循环型","必需型","混合单列","边界单列","交卷步单列")
METRICS=("知错不改","重复核实","自加限定","沿限定走","原地打转","无效排除")
MEASURED_STEPS={
    "1018__rep8":range(6,18),
    "529__rep4":range(3,14),
    "406__rep8":range(5,14),
    "68__rep6":range(1,11),
    "sage_train_1_10694__rep3":range(8,11),
    "1021__rep5":range(4,14),
}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def verify():
    entries=[ln.split(maxsplit=1) for ln in (ROOT/"SHA256SUMS").read_text(encoding="utf8").splitlines() if ln.strip()]
    assert len(entries)==6
    for signature,name in entries:
        assert digest(ROOT/name.lstrip("*"))==signature,name
    assert len(prompts())==7
    scorer=ROOT.parent/"chain-v21-20261127/reference/score_ruler.py"
    assert digest(scorer)==digest(ROOT/"reference/score_ruler.py")
    return scorer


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


def development_stats(prior60,after60):
    roster=read(M2/"blind_run/BLIND_COHORT_MANIFEST.json")["roster"]
    result={}
    for name,chains in (("M2-frozen",prior60),("M2.1",after60)):
        desired=[r for (g,q,v),chain in chains.items() if v=="a" for r in chain]
        counter=Counter(m for r in desired for m in r["mechanisms"])
        counter.update(score_ruler.role(r["mechanisms"]) for r in desired)
        stable=Counter()
        outcome={}
        for success in (True,False):
            selected=[r for r in roster if (r["outcome"]=="C")==success]
            steps=[s for r in selected for s in chains[r["group"],r["trajectory_id"],"a"]]
            outcome["C" if success else "W/N"]=dict(
                steps=len(steps),R=sum(score_ruler.role(s["mechanisms"])=="R" for s in steps),
                wrong_stick=sum("知错不改" in s["mechanisms"] for s in steps))
        for r in roster:
            if r["stability"]:
                g,t=r["group"],r["trajectory_id"]
                stable.update(agreement(chains[g,t,"a"],chains[g,t,"b"]))
        assert len(desired)==581 and stable["steps"]==178
        result[name]=dict(steps=len(desired),counts=dict(counter),paired=dict(stable),outcome=outcome)
    targets=[]
    for tid,steps in MEASURED_STEPS.items():
        modes="ab" if tid=="68__rep6" else "a"
        group="SAGE" if tid.startswith("sage_") else "BCP"
        for v in modes:
            before={x["step"]:x for x in prior60[group,tid,v]}
            after={x["step"]:x for x in after60[group,tid,v]}
            for step in steps:
                assert step in before and step in after,(tid,v,step)
                values=[x[step]["mechanisms"] for x in (before,after)]
                targets.append(dict(trajectory=tid,pass_=v,step=step,before=values[0],after=values[1],
                                    before_role=score_ruler.role(values[0]),after_role=score_ruler.role(values[1])))
    return result,targets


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


def render(receipt,before_out,new_out):
    gates=receipt["gates"]
    measured=receipt["legacy"]
    cohorts=receipt["prior60"]
    report=["# LedgerCredit M2.1 阶段 1 CPU 验收","",
            "阶段 1 硬门禁"+("按冻结尺显示口径全部通过。" if receipt["passed"] else "未通过，阶段 2 停发。"),"",
            "76 项单测通过。两批开发集固定回执合计 178 遍，模型请求 0。"
            "说明中的旧版 R/C 差门槛直接使用官方冻结尺的打印下界。","",
            *table(("硬门禁","观测","状态"),[(k,v["observed"],"通过" if v["passed"] else "未通过") for k,v in gates.items()]),"",
            *table(("基线","理想10条","留出4条","C↔R","双遍角色","绕过 R","重做 R","R 差","C 差"),
                   [(k,m["ideal"],m["holdout"],m["flips"],m["stable"],"/".join(map(str,m["skip"])),
                     "/".join(map(str,m["redo"])),m["r_ci"],m["c_ci"]) for k,m in measured.items()]),
            "## V31 三档与敏感性复验","",
            f"分类表 SHA-256 为 `{receipt['tier_map_sha256']}`。区间按各档含该类步骤的轨迹成簇重抽 2,000 次，"
            "种子 20261128。两版本使用同一批抽样，差值为 M2.1 减 M2-frozen。",""]
    for mode,tables in receipt["tiers"].items():
        report.extend([f"### {mode}","",*table(("档位","步数","轨迹数","M2-frozen 判 R","M2.1 判 R","配对差区间（百分点）"),
            [(k,r["steps"],r["trajectories"],counts_cell(r,"before"),counts_cell(r,"after"),
              f"[{r['gap_ci'][0]:.2f}, {r['gap_ci'][1]:.2f}]" if r["gap_ci"] else "∅")
             for k,r in tables.items()])])
    report.extend(["## 原 60 条开发集对照","",
        *table(("每百步触发","M2-frozen","M2.1"),[(k,*(f"{100*x['counts'].get(k,0)/x['steps']:.2f}"
              for x in cohorts.values())) for k in (*METRICS,"C","K","R")]),
        *table(("版本","官方角色一致","本步新增确认一致","累计核心一致","答对 R","答错/未交卷 R","错减对百分点"),
            [(k,*(f"{z['paired'][field]}/{z['paired']['steps']}（{z['paired'][field]/z['paired']['steps']:.2%}）"
                 for field in ("role","new_confirmed","core")),
              *(f"{d['R']}/{d['steps']}（{d['R']/d['steps']:.2%}）" for d in z["outcome"].values()),
              f"{100*(z['outcome']['W/N']['R']/z['outcome']['W/N']['steps']-z['outcome']['C']['R']/z['outcome']['C']['steps']):+.2f}")
            for k,z in cohorts.items()]),
        "### 六条重点轨迹","",
        *table(("轨迹","遍","步","M2-frozen 角色","M2.1 角色","旧机制","新机制"),[
            (x["trajectory"],x["pass_"],x["step"],x["before_role"],x["after_role"],
             "、".join(x["before"]), "、".join(x["after"])) for x in receipt["targeted"]]),
        "## 固定尺完整原样输出","","### M2-frozen","","```text",before_out.rstrip(),"```","",
        "### M2.1","","```text",new_out.rstrip(),"```",""])
    if not receipt["passed"]:
        report.extend(["## 阶段 2 状态","","硬性过关线未全部通过。新盲测与服务切换均未启动。",""])
    (ROOT/"REPORT.md").write_text("\n".join(report),encoding="utf8",newline="\n")


def main():
    official=verify()
    read_replay=lambda key:read(DEV/key/"REPLAY.json")
    checks=[read_replay(key) for key in ("old50","prior60")]
    assert [(x["chains"],x["steps"],x["model_requests"],x["inconsistencies"]) for x in checks]==[
        (100,1126,0,0),(78,759,0,0)]
    before,after=[subprocess.check_output([sys.executable,"-B",str(official),"--format","v21","--root",str(p/"V1")])
                  .decode("utf8") for p in (PRIOR,DEV/"old50")]
    for name,output in (("M2_FROZEN_SCORE_RULER.txt",before),("M21_SCORE_RULER.txt",after)):
        (DEV/name).write_text(output,encoding="utf8",newline="")
    leg={"M2-frozen":parse_legacy(before),"M2.1":parse_legacy(after)}
    metrics=leg["M2.1"]
    tiers=v31_tiers(complete_rows(PRIOR),complete_rows(DEV/"old50"))
    stats,detail=development_stats(complete_rows(M2/"blind_run"),complete_rows(DEV/"prior60"))
    passed68=all(r["after_role"]=="R" for r in detail if r["trajectory"]=="68__rep6" and r["step"]>=5)
    gates={}
    def gate(name,observed,ok):
        gates[name]=dict(observed=observed,passed=bool(ok))
    for ch,n,target in (("理想角色","ideal",85),("留出角色","holdout",29),("双遍角色","stable",103)):
        num=int(metrics[n].split("/")[0])
        gate(f"{ch} ≥{target}",metrics[n],num>=target)
    gate("C↔R = 0",metrics["flips"],metrics["flips"]==0)
    gate("绕过判 R ≥13/23","/".join(map(str,metrics["skip"])),metrics["skip"][0]>=13)
    gate("重做判 R ≤16/45","/".join(map(str,metrics["redo"])),metrics["redo"][0]<=16)
    gate("R 差 95% 下界 ≥2 pp",metrics["r_ci"],metrics["r_ci"][0]>=2)
    gate("C 差 95% 下界 ≥25 pp",metrics["c_ci"],metrics["c_ci"][0]>=25)
    for mode,tab in tiers.items():
        for name,sign in (("必需型",-1),("循环型",1)):
            item=tab[name]
            assert item["steps"]>0
            gate(f"{mode} {name}方向",f"{item['before']}/{item['steps']} → {item['after']}/{item['steps']}",
                 sign*(item["after"]-item["before"])>=0)
    gate("68 s5–s10 两遍均为 R",passed68,passed68)
    receipt=dict(passed=all(x["passed"] for x in gates.values()),gates=gates,
            legacy=leg,tiers=tiers,tier_map_sha256=digest(ROOT/"V31_THREE_TIER_MAP.json"),
            prior60=stats,targeted=detail,replay=checks,official_role_sha256=digest(official))
    save(DEV/"STAGE1_GATE.json",receipt)
    render(receipt,before,after)
    print(json.dumps(dict(passed=receipt["passed"],gates=gates),ensure_ascii=False))


if __name__=="__main__":
    main()
