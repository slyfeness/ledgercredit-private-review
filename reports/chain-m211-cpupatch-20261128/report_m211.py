"""Evaluate M2.1.1 development-only replays with the frozen score ruler."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import random
import re
import subprocess
import sys

from replay_m211 import ROOT, BASELINE, DEV50, M2_RESULTS, EXPECTED, development_roster
from m21_metrics import agreement, score_ruler, OFFICIAL
from m2_run import prompts
from replay_v212 import rows
from report_v212 import headline, table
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


def verify_frozen():
    for name,count in (("SHA256SUMS",2),("FROZEN_PROMPT_SHA256SUMS",7)):
        lines=(ROOT/name).read_text(encoding="utf8").splitlines()
        assert len(lines)==count
        for line in lines:
            expected,path=line.split(maxsplit=1)
            assert digest(ROOT/path.lstrip("*"))==expected,path
    assert len(prompts())==7
    assert digest(OFFICIAL)=="778a8293ae9845b5f179ab01221200fd3f4848623fd6c9c0d6f19b1849bd5e0b"
    assert digest(ROOT/"V31_THREE_TIER_MAP.json")=="ef1f76f551fed75e3c8cfa8e9dceb4eeaf0b13f16d084cd48c48e243b0c05f4c"


def by_pass(data,pass_):
    return {(g,t):chain for (g,t,v),chain in data.items() if v==pass_}


def paired(data,roster):
    a,b=by_pass(data,"a"),by_pass(data,"b")
    counts=Counter()
    flips=[]
    for item in roster:
        key=item["group"],item["trajectory_id"]
        if not item["stability"]:
            continue
        counts.update(agreement(a[key],b[key]))
        for left,right in zip(a[key],b[key],strict=True):
            first,second=(score_ruler.role(x["mechanisms"]) for x in (left,right))
            if first!=second:
                flip="↔".join(sorted((first,second)))
                flips.append(dict(group=key[0],trajectory=key[1],step=left["step"],a=first,b=second,kind=flip))
    return dict(counts)|{"trajectories":sum(bool(r["stability"]) for r in roster),
                         "flip_counts":{k:sum(x["kind"]==k for x in flips) for k in ("C↔K","K↔R","C↔R")},
                         "flips":flips}


def targets(before,after):
    points=[("BCP","790__rep3",3,"a"),("SAGE","sage_train_2_00286__rep4",8,"a"),
            ("SAGE","sage_train_2_00286__rep4",10,"a"),("SAGE","sage_train_2_03866__rep4",3,"a"),
            ("DSW","2062",8,"a"),("SAGE","sage_train_2_07718__rep7",8,"a"),
            ("DSW","4722",1,"ab"),("BCP","436__rep5",16,"a")]
    result=[]
    for g,prefix,step,passes in points:
        for v in passes:
            matches=[key for key in before if key[0]==g and key[2]==v and key[1].startswith(prefix)
                     and (g!="DSW" or key[1].endswith("__rep6"))]
            assert len(matches)==1,(g,prefix,v)
            key=matches[0]
            old,new=(next(r for r in d[key] if r["step"]==step)["mechanisms"] for d in (before,after))
            result.append(dict(group=g,trajectory=key[1],pass_=v,step=step,
                               before={"role":score_ruler.role(old),"mechanisms":old},
                               after={"role":score_ruler.role(new),"mechanisms":new}))
    return result


def dev50_results():
    roster=development_roster("dev50_new")
    groups={"全部 50 条":roster,
            "BCP + SAGE 40 条":[r for r in roster if r["group"] in ("BCP","SAGE")],
            "DSW 同题新种子 10 条":[r for r in roster if r["group"]=="DSW"]}
    assert [len(v) for v in groups.values()]==[50,40,10]
    before,after=map(complete_rows,(DEV50,M2_RESULTS/"dev50_new"))
    assert set(before)==set(after) and len(after)==68
    versions={}
    for name,data in (("M2.1",before),("M2.1.1",after)):
        a=by_pass(data,"a")
        assert set(a)=={(x["group"],x["trajectory_id"]) for x in roster}
        versions[name]={"outcomes":{k:outcomes(a,v) for k,v in groups.items()},
                        "paired":{k:paired(data,v) for k,v in groups.items()}}
    assert all(d["paired"]["全部 50 条"]["trajectories"]==18 for d in versions.values())
    return {"versions":versions,"targeted":targets(before,after)}


def evaluate():
    baseline={g:complete_rows(BASELINE/"dev_replay"/g) for g in ("old50","prior60")}
    current={g:complete_rows(M2_RESULTS/g) for g in baseline}
    checks={g:read(M2_RESULTS/g/"REPLAY.json") for g in EXPECTED}
    report_text={}
    frozen={}
    for version,scope,old50 in (("M2.1",BASELINE/"dev_replay/old50",baseline["old50"]),
                                ("M2.1.1",M2_RESULTS/"old50",current["old50"])):
        proc=subprocess.check_output([sys.executable,"-B",str(OFFICIAL),"--format","v21","--root",str(scope/"V1")])
        output=proc.decode("utf8")
        report_text[version]=output
        stats=parse_legacy(output)
        stats["unrounded"]=legacy_intervals_unrounded(old50)
        line=re.search(r"^\s*放过线索\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$",output,re.M)
        stats["missed_clue_ideal"]=dict(zip(("ideal","tp","fn","fp"),map(int,line.groups()),strict=True))
        frozen[version]=stats
    before,after=frozen.values()
    gates={}

    def gate(name,observed,passed):
        gates[name]={"observed":observed,"passed":bool(passed)}

    tests=(ROOT/"TEST_RESULTS.txt").read_text(encoding="utf-8-sig")
    tested=int(re.search(r"Ran (\d+) tests",tests)[1])
    gate("单测",f"{tested}/{tested}",tested>=86 and tests.strip().endswith("OK"))
    gate("全部固定回执复放","160 条 / 246 遍 / 2,564 步 × 两轮，差异 0，模型请求 0",
         all((x["trajectories"],x["chains"],x["steps"])==EXPECTED[g]
             and x["replay_runs"]==2 and x["model_requests"]==x["inconsistencies"]==0 for g,x in checks.items()))
    for key,name,den,limit in (("ideal","理想链角色",106,85),("holdout","理想链留出组角色",35,29),
                               ("stable","理想链双遍角色",106,103)):
        n,d=map(int,after[key].split("/"))
        gate(name,after[key],d==den and n>=max(limit,int(before[key].split("/")[0])))
    gate("理想链 C↔R",after["flips"],after["flips"]==0)
    old_clues,new_clues=(v["missed_clue_ideal"] for v in (before,after))
    gate("理想链放过线索",f"{new_clues['tp']}/{new_clues['ideal']}，多报 {new_clues['fp']}",
         new_clues["tp"]>=old_clues["tp"] and new_clues["fp"]<=old_clues["fp"])
    for k,name,limit,den,sign in (("skip","V31 绕过判 R",14,23,1),("redo","V31 重做判 R",16,45,-1)):
        n,d=after[k]
        gate(name,f"{n}/{d}",d==den and sign*n>=max(sign*limit,sign*before[k][0]))
    r_low,c_low=(after["unrounded"][k][0] for k in ("R","C"))
    gate("V31 R 差下界（冻结尺取整）",f"{after['r_ci'][0]} pp（未取整 {r_low:.12f} pp）",
         after["r_ci"][0]>=3 and r_low>=before["unrounded"]["R"][0])
    gate("V31 C 差下界（未取整须大于 25）",f"{after['c_ci'][0]} pp（未取整 {c_low:.12f} pp）",
         after["c_ci"][0]>=25 and c_low>25 and c_low>=before["unrounded"]["C"][0])
    tiers=v31_tiers(baseline["old50"],current["old50"])
    for mode,tab in tiers.items():
        gate(f"V31 三档 {mode}", " / ".join(
            f"{k} {tab[k]['before']}→{tab[k]['after']}/{tab[k]['steps']}" for k in TIERS[:3]),
            all(sign*(tab[k]["after"]-tab[k]["before"])>=0 for k,sign in zip(TIERS[:3],(1,1,-1))))
    roster=development_roster("prior60")
    prior={k:paired(d,roster) for k,d in (("M2.1",baseline["prior60"]),("M2.1.1",current["prior60"]))}
    m,n=(prior[k] for k in ("M2.1","M2.1.1"))
    gate("prior60 双遍角色",fmt(n["role"],n["steps"]),n["steps"]==178 and n["role"]>=max(169,m["role"]))
    targeted={v:[score_ruler.role(row["mechanisms"]) for row in current["prior60"]["BCP","68__rep6",v]
                 if 5<=row["step"]<=10] for v in "ab"}
    gate("prior60 68__rep6 s5–s10",targeted,all(values==["R"]*6 for values in targeted.values()))
    return dict(passed=all(x["passed"] for x in gates.values()),gates=gates,replay=checks,
                frozen=frozen,tiers=tiers,prior60=prior,prior60_target=targeted,
                official_role_sha256=digest(OFFICIAL),tier_map_sha256=digest(ROOT/"V31_THREE_TIER_MAP.json"),
                sealed_benchmark_c_lower_pp=26.0870),report_text


def percent_row(group,version,stats):
    def rates(bucket):
        return fmt(bucket["R"],bucket["steps"]),f"{100*bucket['wrong_stick']/bucket['steps']:.2f}"

    correct,wrong=(rates(stats[k]) for k in ("correct","failed"))
    return (group,version,correct[0],wrong[0],f"{100*stats['r_gap']:+.2f}",
            correct[1],wrong[1],f"{100*stats['wrong_gap']:+.2f}")


def interval(values):
    return f"[{values[0]:.2f}, {values[1]:.2f}]" if values else "—"


def render(receipt,comparison,official):
    evidence=receipt["frozen"]
    lines=["# LedgerCredit M2.1.1 CPU 验收","",
           "**开发集共 160 条。** 本轮使用 `dev50_new` 的 50 条轨迹定位和验证四项修复，现已正式并入开发集。"
           "下次独立检验由 M3 小规模 RL 与另抽新轨迹完成。测试集保持隔离。","",
           "硬门禁"+("全部通过。" if receipt["passed"] else "未全部通过。"),"",
           "全部建链与机制输出均使用已存回执。正确答案只在建链结束后的程序层用于 O1 豁免，文档提取、"
           "Judge 提示词和输入均沿用冻结版本。复放进程禁止网络，GPU 与常驻服务保持原状。","",
           "## 验收","",
           *table(("项目","观测","状态"),[(k,v["observed"],"通过" if v["passed"] else "未通过")
                                          for k,v in receipt["gates"].items() if k!="prior60 68__rep6 s5–s10"]+
                  [("prior60 68__rep6 s5–s10",
                    " / ".join(f"{v} {' '.join(r)}" for v,r in receipt["prior60_target"].items()),
                    "通过" if receipt["gates"]["prior60 68__rep6 s5–s10"]["passed"] else "未通过")]),"",
           *table(("开发批次","条数","遍数","步数","复放轮数","差异","模型请求"),
                  [(g,x["trajectories"],x["chains"],x["steps"],x["replay_runs"],x["inconsistencies"],x["model_requests"])
                   for g,x in receipt["replay"].items()]),"",
           "V31 按轨迹重抽 2,000 次。R 差门槛沿用封存指令中冻结尺的整数显示值，同时核验精确下界对 M2.1 无退化。"
           "C 差额外要求未取整下界严格大于 25.0 pp。","",
           *table(("版本","R 差官方区间","R 差未取整下界（pp）","C 差官方区间","C 差未取整下界（pp）"),
                  [(k,v["r_ci"],f"{v['unrounded']['R'][0]:.12f}",v["c_ci"],f"{v['unrounded']['C'][0]:.12f}")
                   for k,v in evidence.items()]),"",
           f"封存压测表列出的 C 差下界为 {receipt['sealed_benchmark_c_lower_pp']:.4f} pp。"
           f"本次固定回执复放为 {evidence['M2.1.1']['unrounded']['C'][0]:.4f} pp。"
           "仅在内存中提高官方冻结尺输出精度独立复核，得到相同实测值。报告与验收以本次复放为准。","",
           "### V31 固定三档和两种敏感性方案","",
           *table(("方案","归档类别","M2.1 判 R","M2.1.1 判 R","变化的配对 95% 区间（pp）"),
                  [(mode,k,counts_cell(x,"before"),counts_cell(x,"after"),interval(x["gap_ci"]))
                   for mode,values in receipt["tiers"].items() for k,x in values.items()]),"",
           "## dev50_new 开发集对照","",
           "下表使用每条轨迹 a 遍。R 的分子由官方 `score_ruler.role()` 计算。频率按每百步统计，差值为答错或未交卷减答对。","",
           *table(("分组","版本","答对 R","答错或未交卷 R","R 差（pp）","答对知错不改","答错或未交卷知错不改","频率差"),
                  [percent_row(g,v,stats) for v,d in comparison["versions"].items() for g,stats in d["outcomes"].items()]),"",
           *table(("分组","版本","双遍轨迹","角色一致","本步新增确认一致","累计核心一致","C↔K","K↔R","C↔R"),
                  [(g,v,r["trajectories"],*(fmt(r[k],r["steps"]) for k in ("role","new_confirmed","core")),
                    *(r["flip_counts"][k] for k in ("C↔K","K↔R","C↔R")))
                   for v,d in comparison["versions"].items() for g,r in d["paired"].items()]),"",
           "逐步翻转和原始分子、分母见 [DEV50_NEW_COMPARISON.json](DEV50_NEW_COMPARISON.json)。","",
           "### 八个定点步","",
           *table(("组","轨迹","遍","步","M2.1 角色","M2.1.1 角色","M2.1 机制","M2.1.1 机制"),
                  [(x["group"],x["trajectory"],x["pass_"],x["step"],x["before"]["role"],x["after"]["role"],
                    *("、".join(x[v]["mechanisms"]) or "—" for v in ("before","after"))) for x in comparison["targeted"]]),"",
           "## 已知局限","",
           "M3 启动基线与六项局限见 [M2.1.1 封版记录](M211_FREEZE_AND_M3_LIMITATIONS.md)。","",
           "## 冻结尺完整输出",""]
    for name,output in official.items():
        lines.extend([f"### {name}","","```text",output.rstrip(),"```",""])
    (ROOT/"REPORT.md").write_text("\n".join(lines),encoding="utf8",newline="\n")


if __name__=="__main__":
    verify_frozen()
    receipt,official=evaluate()
    comparison=dev50_results()
    save(ROOT/"STAGE1_GATE.json",receipt)
    save(ROOT/"DEV50_NEW_COMPARISON.json",comparison)
    render(receipt,comparison,official)
    print(json.dumps({"passed":receipt["passed"],"gates":receipt["gates"]},ensure_ascii=False))
    sys.exit(0 if receipt["passed"] else 1)
