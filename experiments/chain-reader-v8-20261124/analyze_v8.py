"""Score reviewed answers, derive mechanisms, and generate auditable v8 reports."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,"code")
from chain_extractor import encode,jsonl,replace_text
from mechanisms_v7 import markdown_table
from mechanisms_v8 import COMPARE_FIELDS,MECHANISMS,compare_steps,derive_run,step_sets
from grade_v8 import IDS,collection

VARIANTS={"R1a":"R1","R1b":"R1","R2a":"R2"}
PAIRS=(("R1a","R1b",True),("R1a","R2a",False),("R1a","REF",True),("R1b","REF",True))


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(raw) for raw in path.read_bytes().splitlines() if raw]


def ratio(n,d):
    return f"{n}/{d}（{n/d:.1%}）" if d else f"{n}/{d}（无分母）"


def report(name,lines):
    replace_text(Path(name),"\n".join(lines)+"\n")


def grade_rows():
    internal=load(Path("grading_input.internal.json"))
    answers=collection(Path.cwd())
    assert internal["answers"]==answers
    decisions=load(Path("reviewed_answers.internal.json"))
    assert set(decisions)==set(answers)
    results=[]
    for key,item in answers.items():
        decision=decisions[key]
        assert type(decision["correct"]) is bool and decision["basis"]
        for var,step in item["appearances"]:
            results.append({"query_id":item["query_id"],"variant":var,"coordinate":step,
                            "answer":item["answer"],"gold":internal["gold"][item["query_id"]],
                            "correct":decision["correct"],"basis":decision["basis"],
                            "grader":"Codex；沿用同题与最终答案人工核对实体及所问字段"})
    jsonl(Path("GRADES.jsonl"),results)
    return results


def load_all(graded):
    seal=load(Path("REF/SEAL.json"))
    for p,h in {**seal["hashes"],**seal["a1_hashes"]}.items():
        assert sha256(Path(p).read_bytes()).hexdigest()==h
    recipient={q:defaultdict(dict) for q in IDS}
    for g in graded:
        recipient[g["query_id"]][g["variant"]][g["coordinate"]]=g["correct"]
    complete=[]
    raw={}
    comp={}
    for q in IDS:
        tid=q+"__rep1"
        ref=load(Path("REF")/(tid+".json"))
        a={"query_id":q,"reference":{"steps":ref["steps"],"t_star":ref["reference_t_star"]},
           "judge_knows":any(recipient[q]["M"].values()),"memory_correct_reps":sorted(
                n for n,v in recipient[q]["M"].items() if v)}
        for variant,run in VARIANTS.items():
            chain=load(Path("COMPACT")/tid/(run+".json"))
            raw[q,variant]=rows(Path("READER")/tid/(variant+".jsonl"))
            assert [r["stage"] for r in raw[q,variant]]==[s["stage"] for s in chain["stages"]]
            comp[q,run]=chain
            a["group"]=chain["group"]
            a[variant]=derive_run(chain,raw[q,variant],recipient[q][variant])
        complete.append(a)
    return complete,raw,comp


def summaries(data):
    matches={}
    diffs=defaultdict(list)
    for va,vb,goals in PAIRS:
        label=va+"/"+vb
        totals=defaultdict(lambda:[0,0])
        for item in data:
            left,right=item[va],item["reference" if vb=="REF" else vb]
            counts,issues=compare_steps(left,right,goals)
            for field,ns in counts.items():
                for i,val in enumerate(ns):
                    totals[field][i]+=val
            for field,coords in issues.items():
                for t,i in coords:
                    diffs[label,field].append((item["query_id"],t,i))
            if vb!="REF" or not item["judge_knows"]:
                totals["t_star"][1]+=1
                totals["t_star"][0]+=left["t_star"]==right["t_star"]
                if left["t_star"]!=right["t_star"]:
                    coordinate=next(x for x in [left["t_star"],right["t_star"]] if x is not None)
                    diffs[label,"t_star"].append((item["query_id"],coordinate,None))
        matches[label]=dict(totals)
    return matches,diffs


def checkpoint_report(raw,comp):
    def stage(q,t):
        r=raw[q,"R1a"][t-1]["result"]
        g=comp[q,"R1"]["stages"][t-1]["subgoals"] or []
        return [(g[z["index"]-1],z) for z in r["subgoals"]] if r else []
    def finding(q,t,key,filters,wanted):
        candidates=[(z["index"],z[key]) for g,z in stage(q,t) if filters(
            g["object"].casefold()+" "+g["attribute"].casefold())]
        good=[n for n,v in candidates if wanted(v)]
        return ("命中" if good else "未命中" if candidates else "无对应子目标",
                encode(candidates))
    out=[]
    out.append(("170","t* 是 5 或 6","命中" if computed["170"] in (5,6) else "未命中",computed["170"]))
    def append(q,t,description,key,filters,wanted):
        st,measured=finding(q,t,key,filters,wanted)
        out.append((q,f"#{t} {description}",st,measured))
    append("170",2,"Alan Alda 已在 #1 回答","answered_before",lambda s:"alda" in s,lambda x:x==1)
    for clue,predicate in (("季数",lambda s:"season" in s or "季" in s),
                           ("副制片人署名",lambda s:"produc" in s or "制片" in s)):
        append("170",6,clue+"已在 #5 回答","answered_before",predicate,lambda x:x==5)
    append("170",7,"集数不是必要条件","needed",lambda s:"episod" in s or "集" in s,lambda x:x=="不需要")
    for t,prior in ((12,9),(14,11),(15,9),(16,11),(17,11)):
        append("55",t,f"同查询指向 #{prior}","same_as",lambda s:True,lambda x:x and x["step"]==prior)
    repr_steps=[]
    for t in range(6,19):
        if any("representation" in g["object"].casefold() for g,_ in stage("55",t)):
            repr_steps.append(t)
    for t in repr_steps:
        if t!=repr_steps[0]:
            append("55",t,"Representation 查询指向同一早期目标","same_as",lambda s:"representation" in s,
                   lambda x:x and x["step"] in repr_steps and x["step"]<t)
    for t in (6,8):
        seq=[z["same_as"] for _,z in stage("528",t)]
        out.append(("528",f"#{t} 所有子目标 same_as=null","命中" if seq and all(z is None for z in seq) else "未命中",encode(seq)))
    report("CHECKPOINTS.md",["# 检查点","","仅检查 R1a。保留 A1 实际拆出的子目标。","",
                              *markdown_table(("题目 ID","检查","结果","回执字段"),out),""])
    return Counter(x[2] for x in out)


def raw_content(row):
    if not row["attempts"]:
        return ""
    last=row["attempts"][-1]
    try:
        return json.loads(last["raw_response"])["choices"][0]["message"]["content"] or ""
    except (TypeError,ValueError,KeyError,IndexError):
        return encode(last.get("parsed"))


def gate(m):
    first=m["R1a/R1b"]
    ref=m["R1a/REF"]
    end=m["R1a/R2a"]
    def passes(row,threshold):
        return bool(row[1]) and row[0]/row[1]>=threshold
    rows=[]
    for f in COMPARE_FIELDS:
        rows.append((f"R1a/R1b {f} ≥85%",ratio(*first[f]),passes(first[f],.85)))
    rows.extend([
        ("R1a/R1b t* ≥7/8",ratio(*first["t_star"]),first["t_star"][0]>=7),
        ("R1a/REF 步类别 ≥80%",ratio(*ref["category"]),passes(ref["category"],.8)),
        ("R1a/REF t* 至少 6 题相同，排除 judge_knows",ratio(*ref["t_star"]),ref["t_star"][0]>=6),
        ("R1a/R2a 步类别 ≥80%",ratio(*end["category"]),passes(end["category"],.8))])
    return rows,all(x[2] for x in rows)


def reports(items,raw,comp,grades):
    m,diffs=summaries(items)
    test_rows,passed=gate(m)
    summary=[]
    for name,fields in m.items():
        ks=("category","t_star") if name=="R1a/R2a" else ("category","t_star",*COMPARE_FIELDS)
        summary.extend((name,k,ratio(*fields[k])) for k in ks)
    quality=Counter(g["quality"] for item in items for s in item["reference"]["steps"] for g in s["subgoals"])
    mem=Counter(g["variant"] for g in grades if g["correct"])
    policies=defaultdict(Counter)
    overlaps=defaultdict(lambda:[0,0])
    for a in items:
        for flag in MECHANISMS:
            f,g=(step_sets(a[v],flag) for v in ("R1a","R2a"))
            overlaps[flag][0]+=len(f&g)
            overlaps[flag][1]+=len(f|g)
        for v in VARIANTS:
            policies[v].update(s["category"] or "未判" for s in a[v]["steps"])
    memk=sum(a["judge_knows"] for a in items)
    t_table=[(x["query_id"],x["group"],x["R1a"]["t_star"],x["R1b"]["t_star"],x["R2a"]["t_star"],
             x["reference"]["t_star"],"是" if x["judge_knows"] else "否")
             for x in sorted(items,key=lambda row:row["judge_knows"])]
    totals=len(grade_answers["answers"])
    report("MECH_SUMMARY.md",["# v8 机制与判分","","第一阶段"+("通过" if passed else "未通过")+"。","",
                              "116 个调用坐标。下表每遍各有 116 步，互斥类别按指令顺序取第一项。","",
                              *markdown_table(("类别","R1a","R1b","R2a"),[(k,*(policies[v][k] for v in VARIANTS))
                                         for k in sorted({x for c in policies.values() for x in c})]),"",
                              *markdown_table(("重叠机制","R1a/R2a 两遍都判出 / 任一遍判出"),[
                                  (k,ratio(*overlaps[k])) for k in MECHANISMS]),"",
                              f"记忆对照逐次正确 {ratio(mem['M'],16)}，judge_knows {ratio(memk,8)}。判分核对了 {totals} 个去重后的题目＋答案组合，共 {len(grades)} 次非空答案。",
                              "", *markdown_table(("ID","C/W/N","R1a t*","R1b t*","R2a t*","参考 t*","judge_knows"),
                                                 [tuple("无" if x is None else x for x in r) for r in t_table]),"",
                              "judge_knows 的 t* 单独列于上表末尾，排除于参考充分点门槛。","",
                              *markdown_table(("运行","有证据未交卷（N）","线索被丢（W）","引用自检违反/有 same_as 的子目标"),
                                 [(v,ratio(sum(bool(a[v]["evidence_no_submit"]) for a in items),3),
                                    ratio(sum(a[v]["lost_evidence"] for a in items),2),
                                    ratio(sum(len(a[v]["consistency_violations"]) for a in items),sum(
                                        z["same_as"] is not None for a in items for s in a[v]["steps"] for z in s["subgoals"] or [])))
                                   for v in VARIANTS]),""])
    notes=["# v8 一致性","","第一阶段"+("通过" if passed else "未通过")+"。每种比较的分母写在表内。","",
           *markdown_table(("比较","字段","相同 / 分母"),summary),"",
           *markdown_table(("门槛","实测","过关"),[(x,y,"是" if z else "否") for x,y,z in test_rows]),"",
           "t* 的“无＝无”计相同。自比和端到端用 8 题；参考 t* 的分母排除 judge_knows，门槛仍按至少 6 题相同执行。未判子目标不作默认值。","",
           *markdown_table(("参考 A1 子目标质量","计数"),[(k,ratio(quality[k],sum(quality.values())))
              for k in ("准确","太泛","对象错","漏了查询里的对象")]),"",
           "## 不一致实例","",
           "各比较字段最多列两个真实差异，每例保留紧凑行及三遍原始结构化回答。相同原文可在多个字段差异被引用。",""]
    for (pair,field),examples in diffs.items():
        notes.extend([f"### {pair} · {field}","",f"共 {len(examples)} 处，列 {min(2,len(examples))} 处。",""])
        for q,t,i in examples[:2]:
            before=comp[q,"R1"]["stages"][t-1]["line"]
            other=comp[q,"R2"]["stages"][t-1]["line"]
            target=next(x for x in items if x["query_id"]==q)["reference"]["steps"][t-1]
            notes.extend([f"- {q} 第 {t} 步"+(f" 子目标 {i}" if i else ""),f"  - R1 {before}",f"  - R2 {other}",
                          "  - 参考 "+encode({"category":target["category"],"subgoals":target["subgoals"]}),""])
            for v in VARIANTS:
                notes.extend([f"{v} 原始回答","","```json",raw_content(raw[q,v][t-1]),"```",""])
    notes.extend(["## 问题和下一步","",
                  "- 对照差异按对象、属性和时间坐标回看。A1 若合并同一查询里的不同属性，读链阶段无法逐项回答。",
                  "- 严格重复依程序冻结标志判。语义 same_as 仍依最早的同对象同属性，可能指向更早的非逐字重复查询。",
                  "- 按过关表决定探针。本轮保存这些差异和原回执供复核。",""])
    report("AGREEMENT.md",notes)
    return passed,test_rows,quality


def runtime(items,passed):
    prompts=load(Path("PROMPT_HASHES.json"))
    a=load(Path("A1_RECEIPT.json"))
    r=load(Path("R_RECEIPT.json"))
    seal=load(Path("REF/SEAL.json"))
    by=defaultdict(list)
    for f in Path("SUBGOALS").rglob("*.jsonl"):
        by["A1"].extend(rows(f))
    for f in Path("READER").rglob("*.jsonl"):
        by["R"].extend(rows(f))
    by["M"]=rows(Path("MEMORY.jsonl"))
    table=[]
    earliest={phase:min(x["started_utc"] for row in records for x in row["attempts"])
              for phase,records in by.items()}
    assert datetime.fromisoformat(seal["sealed_utc"])<min(datetime.fromisoformat(earliest[k]) for k in ("R","M"))
    assert {k:len(v) for k,v in by.items()}=={"A1":232,"R":348,"M":16}
    for phase,records in by.items():
        responses=[a for x in records for a in x["attempts"]]
        assert all(sha256(z["request"]["messages"][0]["content"].encode()).hexdigest()==prompts[phase] for z in responses)
        assert all((z["request"]["reasoning_effort"],z["request"]["seed"],z["request"]["max_tokens"],z["request"]["temperature"])
                   ==("medium",2026112004,16384,0) for z in responses)
        table.append((phase,len(records),len(responses),len(responses)-len(records),sum(x["status"]=="未判" for x in records),
                      sum(x["error"]=="json_parse_failed" for x in responses),sum(x["finish_reason"]=="length" for x in responses)))
    report("RUN_LOG.md",["# 思维链 v8 运行记录","","- 冻结划分 664/166，样本 8/8 位于训练集。",
           "- v7 修改只在新目录：严格重复键修复并零调用复算 40×2，v7 原结果哈希保持一致。",
           f"- Judge 运行在共享分配 {a['step_id'].split('.')[0]}，4×TP1、CUDA graph、前缀缓存。A1 {a['step_id']}，读链与记忆 {r['step_id']}。",
           f"- A1 运行 {a['seconds']:.2f} 秒；R 和 M 合计 {r['seconds']:.2f} 秒。参考封存 UTC {seal['sealed_utc']}。",
           "- A1 复用原始请求内容和候选快照，移除动态确认/未确认字段。保留静态题目条件。紧凑行原样保留 v7 B 结论本身。",
           "- 参考依据逐步思考、查询及与所判目标有关的返回片段。封存后使用独立的 A1 和参考哈希校验。",
           "- 标准答案只用于本地人工判分。每个题目＋生成答案组合核对一次，同内容的各次回执复用该判决。",
           f"- 第一阶段{'通过' if passed else '未通过'}。"+("探针资格见过关表及资源记录。" if passed else "按门槛停在第一阶段，未发答题探针。"),
           "",*markdown_table(("阶段","计划坐标","实际模型请求","重问","未判","JSON 失败","长度截断"),table),"",
           "## 提示词 SHA-256","",*(f"- {p} `{sha}`" for p,sha in prompts.items()),""])
    return table


if __name__=="__main__":
    grade_answers=load(Path("grading_input.internal.json"))
    grades=grade_rows()
    items,raw,comp=load_all(grades)
    computed={row["query_id"]:row["R1a"]["t_star"] for row in items}
    checkpoints=checkpoint_report(raw,comp)
    passed,gates,quality=reports(items,raw,comp,grades)
    timing=runtime(items,passed)
    jsonl(Path("MECH_V8.jsonl"),items)
    meta={"gate_passed":passed,"gate_rows":gates,"checkpoints":dict(checkpoints),"quality":dict(quality),
          "timing":timing,"grades":len(grades),"judge_knows":[r["query_id"] for r in items if r["judge_knows"]]}
    replace_text(Path("SUMMARY_INTERNAL.json"),encode(meta)+"\n")
    print(encode(meta))
