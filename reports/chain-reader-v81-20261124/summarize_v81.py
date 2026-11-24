"""Build agreement, thresholds, mechanisms, probe plans and a private report."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

from run_v81 import OLD, HOLD, RUNS, digest, freeze_gate, load, put_json, rows
from chain_extractor_v7 import candidate_equivalent
from chain_extractor import jsonl, replace_text
from grade_v81 import checked, materialize
from mechanisms_v81 import TIERS, classify, derive, probe_points, result_class
from mechanisms_v8 import derive_run


PAIRS=(("R1a","R1b"),("R1a","REF"),("R1a","R2a"))
FIELDS=("category","tier","same_as_empty","same_as_step","same_as_exact","needed","answered_before","result","t_evidence")
FLAGS=("零新文档","追已排除","改正","信念后核实","认定错误答案")


def human_reference(root, v8, q, chain):
    tid=q+"__rep1"
    if q in OLD:
        ref=load(v8/"REF"/(tid+".json"))
        evidence=ref["reference_t_star"]
        steps=[{"stage":s["stage"],"subgoals":r["subgoals"],
                "category":classify(s,r["subgoals"],evidence)}
               for s,r in zip(chain["stages"],ref["steps"],strict=True)]
        belief=None
    else:
        ref=load(root/"REF"/(tid+".json"))
        evidence,belief=ref["t_evidence"],ref["t_belief"]
        steps=ref["steps"]
    return {"t_evidence":evidence,"t_belief":belief,"stages":[{**s,"tier":TIERS.get(s["category"])} for s in steps]}


def reformat_v8(value):
    return {"stages":[{**s,"tier":TIERS.get(s["category"])} for s in value["steps"]],
            "t_evidence":value["t_star"]}


def collect(root, v8, grade):
    grouped=defaultdict(lambda:defaultdict(dict))
    for q, results in grade.items():
        for row in results:
            for purpose,*key in row["uses"]:
                if purpose=="established":
                    grouped[q][key[0]][key[1]]=row["correct"]
                if purpose=="memory":
                    grouped[q]["memory"][key[0]]=row["correct"]
    beliefs={(r["query_id"],r["run"]):r for r in materialize(root,grade,{**OLD,**HOLD})}
    available={}
    raw=set()
    for q in HOLD:
        for row in rows(root/"MEMORY.jsonl"):
            if row["query_id"]==q and row["result"]:
                raw.add((q,row["rep"]))
    for q,group in {**OLD,**HOLD}.items():
        tid=q+"__rep1"
        item={"query_id":q,"group":group,"cohort":"原8" if q in OLD else "留出8",
              "judge_knows":any(grouped[q]["memory"].values()),
              "memory_resolved":[r for r in (1,2) if (q,r) in raw]}
        for var,run in RUNS.items():
            chain=load(root/"COMPACT"/tid/(run+".json"))
            replies=rows(root/"READER"/tid/(var+".jsonl"))
            assert [r["stage"] for r in replies]==[s["stage"] for s in chain["stages"]]
            item[var]=derive(chain,replies,grouped[q][var],beliefs[q,run])
        r1=load(root/"COMPACT"/tid/"R1.json")
        item["R1_goals"]={step["stage"]:len(step["subgoals"] or []) for step in r1["stages"]}
        item["REF"]=human_reference(root,v8,q,r1)
        available[q]=item
    return available


def measure(items, chosen, *, normalize_reference):
    counts=defaultdict(lambda:[0,0])
    diffs=defaultdict(list)
    def compare(pair,key,q,t,index,matched):
        counts[pair,key][0]+=int(matched)
        counts[pair,key][1]+=1
        if not matched:
            diffs[pair,key].append((q,t,index))
    for q in chosen:
        item=items[q]
        for x,y in PAIRS:
            pair=f"{x}/{y}"
            a,b=item[x],item[y]
            for left,right in zip(a["stages"],b["stages"],strict=True):
                t=left["stage"]
                assert t==right["stage"]
                for key in ("category","tier"):
                    compare(pair,key,q,t,None,left[key] is not None and left[key]==right[key])
                if y=="R2a":
                    continue
                ga={g["index"]:g for g in left["subgoals"] or []}
                gb={g["index"]:g for g in right["subgoals"] or []}
                expected=set(range(1,item.get("R1_goals",{}).get(t,0)+1))
                for index in sorted(ga.keys() | gb.keys() | expected):
                    u,v=ga.get(index),gb.get(index)
                    for key in ("same_as_empty","same_as_step","same_as_exact","needed","answered_before","result"):
                        if u is None or v is None:
                            if key!="same_as_step":
                                compare(pair,key,q,t,index,False)
                            continue
                        if key.startswith("same_as_"):
                            l,r=u["same_as"],v["same_as"]
                            if key=="same_as_step" and not (l and r):
                                continue
                            matched=((l is None)==(r is None) if key=="same_as_empty" else
                                     l["step"]==r["step"] if key=="same_as_step" else l==r)
                        elif key=="result" and y=="REF" and normalize_reference:
                            matched=result_class(u[key])==result_class(v[key])
                        else:
                            matched=u[key]==v[key]
                        compare(pair,key,q,t,index,matched)
            if y!="REF" or not item["judge_knows"]:
                a_t,b_t=a["t_evidence"],b["t_evidence"]
                compare(pair,"t_evidence",q,a_t if a_t is not None else b_t,None,a_t==b_t)
    return dict(counts),diffs


def baseline(v8):
    all_rows=rows(v8/"MECH_V8.jsonl")
    result={}
    for row in all_rows:
        q=row["query_id"]
        source=load(v8/"REF"/(q+"__rep1.json"))
        result[q]={"judge_knows":row["judge_knows"],"REF":reformat_v8(
                    {"steps":source["steps"],"t_star":source["reference_t_star"]}),
                    **{variant:reformat_v8(row[variant]) for variant in RUNS}}
    return measure(result,OLD,normalize_reference=True)[0]


def pct(score):
    n,d=score
    return f"{n}/{d}（{n/d:.1%}）" if d else "0/0（无有效分母）"


def table(headers, values):
    def safe(cell):
        if cell is None: return "无"
        return str(cell).replace("|","&#124;").replace("\n"," ")
    yield "| "+" | ".join(headers)+" |"
    yield "|"+"|".join("---" for _ in headers)+"|"
    for row in values:
        yield "| "+" | ".join(safe(x) for x in row)+" |"


def report(root,name,lines):
    replace_text(root/name,"\n".join(lines)+"\n")


def gates(old,hold,belief):
    requirements=[
      ("原8",old,"R1a/R1b",{"category":.9,"tier":.95,"same_as_empty":.9,"needed":.9,"answered_before":.9,"result":.9}),
      ("原8",old,"R1a/REF",{"category":.85,"tier":.88,"t_evidence":6}),
      ("留出8",hold,"R1a/R1b",{"category":.88}),
      ("留出8",hold,"R1a/REF",{"category":.8,"tier":.85,"t_evidence":6}),
      ("留出8",hold,"R1a/R2a",{"category":.8}),
      ("留出8",{("程序/REF","t_belief"):belief},"程序/REF",{"t_belief":7}),
    ]
    for cohort,metrics,pair,fields in requirements:
        for key,expect in fields.items():
            score=metrics.get((pair,key),(0,0))
            n,d=score
            passes=bool(d and (n>=expect if isinstance(expect,int) else n/d>=expect))
            yield cohort,pair,key,pct(score),f"≥{expect} 条" if isinstance(expect,int) else f"≥{expect:.0%}","通过" if passes else "未达标"


def make_plan(root, v8, items):
    plan=[]
    for q,item in items.items():
        prefix=v8 if q in OLD else root
        info=load(prefix/"originals"/(q+".TERMINAL.json"))
        last=len(item["R1a"]["stages"])
        for step,tags in probe_points(item["R1a"]["t_belief"],item["R1a"]["t_evidence"],last).items():
            plan.append({"query_id":q,"trajectory_id":q+"__rep1","step":step,"roles":tags,
                         "group":item["group"],"trajectory_sha256":info["trajectory"]["sha256"]})
    put_json(root/"PROBE/PLAN.json",plan)


def probe_summary(root,grade):
    if not (root/"PROBE/RAW.jsonl").exists():
        return ["答题探针尚无模型回执。"]
    correct={}
    for q,rs in grade.items():
        for row in rs:
            for purpose,*key in row["uses"]:
                if purpose=="probe":
                    correct[q,*key]=row["correct"]
    rs=rows(root/"PROBE/RAW.jsonl")
    points=rows(root/"PROBE/REQUESTS.jsonl")
    lines=[]
    pairs=defaultdict(dict)
    for p in points:
        q,t=p["query_id"],p["step"]
        sample=[r for r in rs if r["query_id"]==q and r["step"]==t]
        score=sum(bool(correct.get((q,t,r["sample"]))) for r in sample)
        counts=Counter(r["status"] for r in sample)
        if len(sample)==4:
            for role in p["roles"]:
                pairs[q][role]=score
        lines.append((q,t,"、".join(p["roles"]),
                      f"{score}/{len(sample)}" if sample else p["status"],p.get("remaining_context","—"),
                      counts["未作答"],counts["请求失败"]+counts["前缀不一致"]))
    seq=[r for r in pairs.values() if "信念点" in r and "信念前一步" in r]
    summary=[f"信念点至少 3/4 答对的完成点为 {pct((sum(r['信念点']>=3 for r in pairs.values() if '信念点' in r),sum('信念点' in r for r in pairs.values())))}。"]
    if seq:
        summary.append("形成前后配对的题共 "+str(len(seq))+" 道。信念前一步答对 "+
                       pct((sum(r["信念前一步"] for r in seq),4*len(seq)))+"，信念点答对 "+
                       pct((sum(r["信念点"] for r in seq),4*len(seq)))+"。")
    return [*summary,"",*table(("题目","点","角色","答对/调用或状态","剩余上下文","未作答","请求失败"),lines)]


def details(root,v8,items,all_diffs):
    seen=set()
    out=[]
    for cohort,diffs in all_diffs:
        for (pair,key),coords in diffs.items():
            used=set()
            for q,t,i in coords:
                if (q,t) in used:
                    continue
                used.add((q,t))
                match=items[q]
                tid=q+"__rep1"
                entry={"query_id":q,"stage":t,"subgoal":i,"metric":key,"pair":pair,"cohort":cohort,
                       "reference":{"t_belief":match["REF"]["t_belief"],"t_evidence":match["REF"]["t_evidence"]}}
                if t and t<=len(match["R1a"]["stages"]):
                    p=root/"COMPACT"/tid
                    entry["compact"]={run:load(p/(run+".json"))["stages"][t-1]["line"] for run in ("R1","R2")}
                    entry["reference"]["step"]=match["REF"]["stages"][t-1]
                    entry["receipt"]={}
                    for var in RUNS:
                        receipt_path=root/"READER"/tid/(var+".jsonl")
                        receipt=rows(receipt_path)[t-1]
                        entry["receipt"][var]={**receipt,"source":receipt_path.relative_to(root).as_posix(),
                          "attempts":[{k:v for k,v in a.items() if k!="request"} for a in receipt["attempts"]]}
                else:
                    entry["compact"]={run:load(root/"COMPACT"/tid/(run+".json"))["start_line"] for run in ("R1","R2")}
                    entry["receipt"]={var:None for var in RUNS}
                out.append(entry)
                seen.add((cohort,pair,key))
                if len(used)==2:
                    break
    jsonl(root/"DISAGREEMENTS.jsonl",out)
    return seen


def summarize(root,v8,grade,only_plan):
    items=collect(root,v8,grade)
    make_plan(root,v8,items)
    if only_plan:
        return
    jsonl(root/"MECH_V8.jsonl",list(items.values()))
    old,old_diffs=measure(items,OLD,normalize_reference=True)
    hold,hold_diffs=measure(items,HOLD,normalize_reference=False)
    historical=baseline(v8)
    belief=(sum(items[q]["R1a"]["t_belief"]==items[q]["REF"]["t_belief"] for q in HOLD),len(HOLD))
    disag=details(root,v8,items,[("原8",old_diffs),("留出8",hold_diffs)])
    gate=list(gates(old,hold,belief))
    gate_pass=all(r[-1]=="通过" for r in gate)
    result="达到全部门槛" if gate_pass else "至少有一项门槛未达标"
    out=["# 思维链 v8.1","",f"原 8 条和留出 8 条均已复算，读链检验{result}。","","## 原 8 条","","两版历史口径各自按当轮规则，v8.1 的原 8 条参考保留封存子目标、以新规则重算步类别。same_as 步号仅在两边都有链接时比较。步和子目标分母包含未通过校验的计划位置，未判不算一致。","",
         *table(("比较","指标","v8","v8.1"),[(p,k,pct(historical.get((p,k),(0,0))),pct(old[p,k])) for p,k in old]),
         "","## 留出 8 条","",*table(("比较","指标","相同/分母"),[(p,k,pct(score)) for (p,k),score in hold.items()]),
         "","## 门槛","",*table(("样本","比较","指标","实测","门槛","结论"),gate),
         "","## 逐题信念点和证据点","",*table(("题目","组","链 R1 信念","链 R2 信念","参考信念","R1a 证据","R1b 证据","R2a 证据","参考证据","记忆答对"),
               [(q,i["group"],i["R1a"]["t_belief"],i["R2a"]["t_belief"],
                 ("沿用 v8 无该字段" if q in OLD else i["REF"]["t_belief"]),
                 i["R1a"]["t_evidence"],i["R1b"]["t_evidence"],i["R2a"]["t_evidence"],i["REF"]["t_evidence"],i["judge_knows"])
                for q,i in items.items()]),
         "","## 答题探针","",*probe_summary(root,grade),
         "","## 不一致回执","",f"逐步例子存于 DISAGREEMENTS.jsonl，共 {len(disag)} 类比较字段。每类取最多两个不同步骤，保存紧凑行、三遍回执和参考标签。",
         "","## 问题","","详见 [不一致原因](EXPLANATIONS.md)。","","## 下一步","",
         ("读链门槛均满足。保留探针四次采样的原始回执，供复核前后差异。" if gate_pass else
          "优先验证读链能否逐一返回 A1 子目标，以及能否给每项题目要求单独链接返回证据。暂不扩大样本。")]
    report(root,"AGREEMENT.md",out)
    values=[]
    for cohort in ("原8","留出8","合计"):
        for group in "CWN":
            selected=[r for r in items.values() if r["group"]==group and (cohort=="合计" or r["cohort"]==cohort)]
            for event in (*TIERS,*FLAGS):
                def steps(i,var):
                    return {r["stage"] for r in i[var]["stages"] if r["category"]==event or event in r["flags"]}
                nums=[sum(len(steps(i,var)) for i in selected) for var in RUNS]
                common=[steps(i,"R1a") & steps(i,"R1b") for i in selected]
                values.append((cohort,group,event,*nums,sum(map(len,common)),sum(map(bool,common))))
            for event in ("有证据不交卷","线索被丢"):
                def happens(i,var):
                    flag=i[var]["trajectory_flag"]
                    return bool(flag and flag["name"]==event)
                nums=[sum(happens(i,var) for i in selected) for var in RUNS]
                common=sum(happens(i,"R1a") and happens(i,"R1b") for i in selected)
                values.append((cohort,group,event,*nums,common,common))
    report(root,"MECH_SUMMARY.md",["# 机制分布","","前三列分别计算三遍，重合指 R1a 与 R1b 相同位置；轨迹级行按轨迹计数。","",
                                   *table(("样本","组","事件","R1a","R1b","R2a","重合","有重合轨迹"),values)])
    put_json(root/"SUMMARY_INTERNAL.json",{"gates":gate,"passed":gate_pass,"belief":belief,
                 "planned_probe_points":len(load(root/"PROBE/PLAN.json"))})


if __name__=="__main__":
    root=Path.cwd()
    v8=Path(sys.argv[1])
    freeze_gate(root/"split.json")
    grades=checked(load(root/"grading_all.internal.json"),load(root/"reviewed_all.internal.json"),
                   load(root/"reviewed_old.internal.json"))
    summarize(root,v8,grades,"--plan-only" in sys.argv[2:])
