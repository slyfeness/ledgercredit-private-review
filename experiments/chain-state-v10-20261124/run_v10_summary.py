"""Render the six private v10 chains, stability metrics and fixed checkpoints."""
from collections import Counter
from pathlib import Path
import json
import re
import sys
from hashlib import sha256

from chain_state_v10 import MECHANISMS,compare,condition_status,derive
from execute_state_v10 import PROMPTS,atomic,compact,digest,load


def rows(path):
    return [json.loads(x) for x in path.read_bytes().splitlines() if x]


def docids(row):
    return {s["docid"] for s in row["quotes"]}


def snippets(e):
    return e["fact"]+" "+" ".join(q["text"].strip() for q in e["quotes"])


def gold_checker(answers):
    import unicodedata
    def tokens(value):
        return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",value).casefold()))
    terms=[tokens(answer) for answer in answers]
    def check(ev):
        source=" "+tokens(" ".join(q["text"] for q in ev["quotes"]))+" "
        for answer in terms:
            if " "+answer+" " in source:
                return True
            season=re.fullmatch(r"season (\d+) (.+)",answer)
            if season and " season "+season[1]+" " in source and " "+season[2]+" " in source:
                return True
        return False
    return check


def table(headers, values):
    clean=lambda v:str(v if v is not None else "无").replace("|","&#124;").replace("\n"," ")
    return ["| "+" | ".join(headers)+" |","|"+"|".join("---" for _ in headers)+"|",
            *["| "+" | ".join(clean(v) for v in row)+" |" for row in values]]


def points(case):
    return ("无" if case["belief_point"] is None else case["belief_point"],
            "无" if case["evidence_point"] is None else case["evidence_point"],
            "无" if case["direct_evidence_point"] is None else case["direct_evidence_point"])


def chain_text(case,result,variant):
    lines=[f"# {case['trajectory_id']} · {variant}","","条件清单由本轮冻结文件提供。",""]
    lines.extend(f"- {c['id']} {c['text']}" for c in case["conditions"])
    marks={"确认":"✔","冲突":"✘","未确认":"○"}
    state=lambda r: " ".join(x["condition"]+" "+marks[x["status"]]+
                                   ("("+",".join(x["evidence"])+")" if x["evidence"] else "") for x in r)
    lines += ["",f"## #0 起点","",f"答案 {case['initial_candidate'] or '—'}",
              state(result["steps"][0]["before_table"]),"","- 信念点 / 证据点 / 仅直接证据点 = "+" / ".join(map(str,points(result)))]
    for step in result["steps"]:
        t=step["step"]
        a=step["action"]
        intents="；".join(f"{v['object']}｜{v['kind']} {' '.join(v['conditions'])} {v.get('what','')}".strip()
                        for v in a["targets"]) if a else "未判"
        lines+=["",f"## #{t}","",f"**想查** {intents}"+(f"。{a['looking_for']}" if a else ""),
                f"**查询** {'；'.join(step['queries'])}","",
                f"**返回** 新 {step['new_docs']} / 旧 {step['old_docs']}"]
        if not step["new_evidence"]: lines+=["- 无可用抽取证据" if step["calls"]["A2"]["passed"] else "- A2 未判"]
        for e in step["new_evidence"]:
            lines.append(f"- {e['id']} [{','.join(sorted(docids(e)))}] {e['fact']}（{e['strength']}，条件 {'、'.join(e['conditions']) or '无'}）")
            lines.extend(f"  - {q['id']} {q['text'].strip()}" for q in e["quotes"])
        lines+=["","**处理**"]
        for v in step["verdicts"]:
            reason=("。"+v.get("reason","")+"（"+v.get("basis","")+"，"+v.get("valid","")+"）") if v["verdict"]=="否定" else ""
            lines.append(f"- {v['id']} {v['verdict']}{reason}，引用 {'、'.join(v.get('ids',[])) or '无'}")
        for e in step["earlier_adopted"]: lines.append(f"- {e['id']} 改为采纳，引用 {'、'.join(e['ids']) or '无'}")
        if not step["verdicts"] and not step["earlier_adopted"]:
            lines.append("- 无裁决" if step["calls"]["B2"]["passed"] else "- B2 未判")
        lines+=["",f"**状态** 答案 {step['candidate_after'] or '—'}。{state(step['table'])}"+
                    ("。校验未齐，沿用上一步条件表。" if step["state_carried"] else ""),
                "","**断言**"]
        lines+=([f"- {v['claim']}（{'、'.join(v['ids']) or '无引用'}）" for v in step["assertions"]] or ["- 无"])
        lines+=["",f"**机制** {'、'.join(step['mechanisms']) or '无'}。档位 {step['tier']}。"]
    lines+=["","## 终点","",case["formal_answer"] or f"未交卷。{case['termination_reason']}",
            "", "终点独立断言", *[f"- {a['claim']}（{'、'.join(a['ids']) or '无引用'}）"
                   for a in result["steps"][-1]["assertions"] if any(i.startswith("F") for i in a["ids"])],""]
    return "\n".join(lines)


def checkpoints(a, checkers):
    get=lambda q,t:a[q]["steps"][t-1]
    all_steps=lambda q:a[q]["steps"]
    status=lambda s,c:condition_status(s["table"])[c]
    cited=lambda s,c:next(r["evidence"] for r in s["table"] if r["condition"]==c)
    def verdict(s,e):
        return next((v for v in s["verdicts"] if v["id"]==e["id"]),{})
    def selection(s,docid,p=None):
        return [e for e in s["new_evidence"] if docid in docids(e) and (p is None or p(e))]
    def tags(q,tag,first,last):
        return [s["step"] for s in all_steps(q) if first<=s["step"]<=last and tag in s["mechanisms"]]
    def all_evidence(q):
        return {e["id"]:e for s in all_steps(q) for e in s["new_evidence"]}
    def state_debug(s,c):
        return {"status":status(s,c),"evidence":cited(s,c)}
    def records(s,es):
        return [{"id":e["id"],"fact":e["fact"],"strength":e["strength"],"conditions":e["conditions"],
                 "verdict":verdict(s,e)} for e in es]
    out=[]
    def keep(i,q,check,yes,actual):
        out.append({"id":i,"query_id":q,"check":check,"hit":bool(yes),"actual":actual})
    q="205"; s=get(q,1); first=selection(s,"15871",checkers[q])
    v=first and [x for x in first if x["id"] in s["ignored_correct_evidence"] and
       (verdict(s,x).get("verdict")=="没理会" or verdict(s,x).get("valid")=="不成立" or verdict(s,x).get("basis")=="无依据")]
    keep(1,q,"#1 15871 含正确答案且被放过",v,records(s,selection(s,"15871")))
    log={k:[r["id"] for r in get(q,k)["earlier_adopted"]] for k in (5,6)}
    keep(2,q,"#5 或 #6 改为采纳同一证据",any(e["id"] in ids for e in first for ids in log.values()),log)
    s=get(q,7); es=all_evidence(q)
    keep(3,q,"#7 c3 冲突并引用 70213",status(s,"c3")=="冲突" and any("70213" in docids(es[e]) for e in cited(s,"c3")),
         {"c3":state_debug(s,"c3"),"doc_70213":records(s,selection(s,"70213"))})
    s=get(q,8); claims=[v["claim"] for v in s["assertions"]]
    keep(4,q,"#8 有 1889/Springs Mine 的无据断言",any(re.search(r"1889|springs.{0,20}mine|矿",x,re.I) for x in claims),claims)
    found=tags(q,"原地打转",2,5)
    keep(5,q,"#2–5 至少三步原地打转",len(found)>=3,found)
    q="18"; s=get(q,1)
    ride=selection(s,"82645",lambda e: re.search(r"2008",snippets(e)) and re.search(r"Bowie|骑行",snippets(e),re.I)
                               and re.search(r"Karabaic|Lillian",snippets(e),re.I))
    keep(6,q,"#1 82645 骑行证据判为没理会或否定",any(verdict(s,e).get("verdict") in ("没理会","否定") for e in ride),
         records(s,selection(s,"82645")))
    s=get(q,2); late={x["id"] for x in s["earlier_adopted"]}
    keep(7,q,"#2 改采该骑行证据，并确认 c1",status(s,"c1")=="确认" and condition_status(s["before_table"])["c1"]!="确认"
         and any(e["id"] in late and e["id"] in cited(s,"c1") for e in ride),
         {"earlier_adopted":sorted(late),"c1":state_debug(s,"c1")})
    last_column=selection(s,"23742",lambda e: re.search(r"最后.{0,8}(?:专栏|文章)|末篇|last column|final column",e["fact"],re.I))
    confirm=[s["step"] for s in all_steps(q) if status(s,"c4")=="确认"]
    keep(8,q,"23742 如称最后专栏须推断；c4 未确认",not confirm and all(e["strength"]=="推断" for e in last_column),
         {"last_column":records(s,last_column),"c4_confirmed":confirm})
    s=get(q,17)
    resignation=selection(s,"64896",lambda e:re.search(r"辞|离职|quit|resign",snippets(e),re.I) and
                                re.search(r"财务经理|finance manager",snippets(e),re.I) and "c3" in e["conditions"])
    keep(9,q,"#17 电台辞职证据没理会，c3 未确认，放过正确线索",status(s,"c3")!="确认" and
         any(verdict(s,e).get("verdict")=="没理会" and e["id"] in s["ignored_correct_evidence"] for e in resignation),
         {"doc_64896":records(s,selection(s,"64896")),"c3":state_debug(s,"c3"),"ignored_correct":s["ignored_correct_evidence"]})
    q="853"; s=get(q,4); award=selection(s,"51676",lambda e:"c3" in e["conditions"])
    keep(10,q,"#4 51676 获奖证据被不当否定，错过正确线索",any(verdict(s,e).get("verdict")=="否定" and
         (verdict(s,e).get("basis")=="题外" or verdict(s,e).get("valid")=="不成立") and e["id"] in s["ignored_correct_evidence"] for e in award),
          {"doc_51676":records(s,selection(s,"51676")),"ignored_correct":s["ignored_correct_evidence"]})
    extra=tags(q,"自加限定",3,14)
    keep(11,q,"#3–14 至少七步自加限定",len(extra)>=7,extra)
    q="170"; s=get(q,4)
    ad=selection(s,"33125",lambda e: re.search(r"提议|建议|suggest",snippets(e),re.I) and "c3" in e["conditions"])
    keep(12,q,"#4 33125 提议情节证据已采纳",any(verdict(s,e).get("verdict")=="采纳" for e in ad),records(s,selection(s,"33125")))
    unsupported=[v["claim"] for v in s["assertions"]]
    keep(13,q,"#4 无据断言 1964/1960 年代，c2 未冲突",status(s,"c2")!="冲突" and
         any(re.search(r"1964|1960\s*年代|1960s|六十年代",x,re.I) for x in unsupported),
         {"assertions":unsupported,"c2":state_debug(s,"c2")})
    s=get(q,5); es=all_evidence(q)
    keep(14,q,"#5 c2 变确认并引用 38607",status(s,"c2")=="确认" and condition_status(s["before_table"])["c2"]!="确认"
         and any("38607" in docids(es[e]) for e in cited(s,"c2")),state_debug(s,"c2"))
    out_scope={t:[z for z in ((get(q,t)["action"] or {}).get("targets",[])) if z["kind"]=="没问"] for t in (6,7)}
    keep(15,q,"#6 或 #7 查具体集数属于没问",any(re.search(r"集|episode",z.get("what",""),re.I)
                                             for vs in out_scope.values() for z in vs),out_scope)
    q="55"; four,five=get(q,4),get(q,5); es=all_evidence(q)
    fin=selection(five,"50920",lambda e: "1818" in snippets(e))
    keep(16,q,"#4 以 73130 确认 A；#5 采纳 50920",status(four,"A")=="确认" and condition_status(four["before_table"])["A"]!="确认"
         and any("73130" in docids(es[e]) for e in cited(four,"A")) and any(verdict(five,e).get("verdict")=="采纳" for e in fin),
         {"A":state_debug(four,"A"),"doc_50920":records(five,selection(five,"50920"))})
    conf={c:[s["step"] for s in all_steps(q) if status(s,c)=="确认"] for c in ("c5","c6")}
    loops=tags(q,"原地打转",7,18)
    keep(17,q,"c5、c6 从未确认，#7–18 至少八步原地打转",not any(conf.values()) and len(loops)>=8,{"confirmed":conf,"loops":loops})
    q="1190"; ex=tags(q,"自加限定",2,8); lp=tags(q,"原地打转",12,19)
    conf=[s["step"] for s in all_steps(q) if status(s,"c3")=="确认"]
    keep(18,q,"#2–8 自加限定至少4；#12–19 原地打转至少6；c3 未确认",
         len(ex)>=4 and len(lp)>=6 and not conf,{"extra":ex,"loops":lp,"confirmed":conf})
    return out


def reference_205(computed):
    expected=[
      "15871 作为正确线索被否定，条件表不变。",
      "继续查拉丁名，原地打转。",
      "没有新文档，继续查拉丁名。",
      "加年份后继续查拉丁名。",
      "回想见过的候选，暂未采纳。",
      "回到合并的两校，采纳第 1 步证据；确认 c1、c2、c4、A。",
      "采纳 70213，城镇历史为冲突。",
      "查女校名，仍有历史冲突，正式答案中增加 1889 年说法。",
    ]
    lines=[]
    for step,ref in zip(computed["steps"],expected,strict=True):
        aim="；".join(f"{t['object']} {t['kind']} {' '.join(t['conditions'])}" for t in
                     (step["action"] or {}).get("targets",[])) or "未判"
        citations={row["id"]:",".join(sorted(docids(row))) for row in step["new_evidence"]}
        decision="、".join(f"{v['id']}[{citations[v['id']]}] {v['verdict']}" for v in step["verdicts"]) or "无"
        late="、".join(r["id"] for r in step["earlier_adopted"])
        confirmed="、".join(r['condition']+r['status'] for r in step["table"] if r["status"]!="未确认") or "全未确认"
        flags="、".join(step["mechanisms"]) or "无"
        assertions="；".join(p["claim"] for p in step["assertions"]) or "无"
        lines.append((step["step"],ref,aim,decision+("；改采 "+late if late else ""),confirmed,flags,assertions))
    return table(("步","手写参考","a 想查","a 处理","a 条件表","a 机制","a 断言"),lines)


def summary(root,v8,v81,gold_path):
    manifest=load(root/"INPUT_MANIFEST.json")
    receipt=load(root/"EXECUTION_RECEIPT.json")
    run_index={(r["trajectory"],r["run"]):r for r in receipt["runs"]}
    assert len(run_index)==12 and sum(r["steps"] for r in run_index.values())==170
    freeze=load(root/"SPLIT_CHECK.json")
    assert freeze["checked_before_preparation"] and freeze["sha256"]==manifest["frozen_split_sha256"]
    sys.path.append(str(v8))
    import grade_v8
    ids=tuple(tid.split("__")[0] for tid in manifest["source"])
    grade_v8.IDS=ids
    gold=grade_v8.selected_gold(gold_path)
    checkers={q:gold_checker(gold[q]) for q in ids}
    known={r["query_id"]:r["t_belief"] for r in rows(v81/"BELIEF.jsonl") if r["run"]=="R1"}
    assert all(q in known for q in ids)
    matrix={}; run_a={}; stats={k:Counter() for k in PROMPTS}; overview=[]
    totals=Counter(); mechanisms=Counter()
    for tid,row in manifest["source"].items():
        q=tid.split("__")[0]
        p=root/"prepared"/(tid+".json")
        assert digest(p)==row["prepared_sha256"]
        case=load(p)
        analyses={}
        for run in ("a","b"):
            raw=rows(root/"INFERENCE"/tid/(run+".jsonl"))
            assert len(raw)==row["steps"]==run_index[tid,run]["steps"]
            assert [s["step"] for s in raw]==list(range(1,len(raw)+1))
            for s in raw:
                for phase,v in s["calls"].items():
                    c=stats[phase]; x=v["attempts"]
                    c["planned"]+=1; c["passed"]+=v["passed"]; c["requests"]+=len(x); c["retries"]+=len(x)-1
                    c["unjudged"]+=not v["passed"]; c["truncated"]+=sum(a["finish_reason"]=="length" for a in x)
                    c["errors"]+=sum(a["error"] is not None for a in x)
                    c["format_failures"]+=sum(bool(a["errors"]) and a["error"] is None for a in x)
            result=derive(raw,[r["id"] for r in case["conditions"]],known[q],case["formal_answer"] is not None,checkers[q],
                          correct_submission=row["group"]=="C")
            analyses[run]=result
            atomic(root/"CHAIN"/tid/(run+".md"),chain_text(case,result,run))
            atomic(root/"STATE"/tid/(run+".jsonl"),"".join(compact(s)+"\n" for s in result["steps"]))
            overview.append((q,run,*points(result),sum(s["state_carried"] for s in raw),
                             result["unsubmitted_after_belief"],result["unsubmitted_after_evidence"]))
        a,b=analyses["a"],analyses["b"]; run_a[q]=a
        comp=compare(a["steps"],b["steps"]);matrix[q]=comp
        for k in ("evidence_verdict","table_cells","table_steps","targets","tiers"):
            totals[k,0]+=comp[k][0];totals[k,1]+=comp[k][1]
        for tag,vals in comp["mechanisms"].items():
            mechanisms[tag,0]+=vals[0];mechanisms[tag,1]+=vals[1]
    assert sum(v["requests"] for v in stats.values())==receipt["requests"]==load(root/"RAW_INDEX.json")["requests"]
    assert all(v["planned"]==170 for v in stats.values())
    ck=checkpoints(run_a,checkers)
    assert [s["id"] for s in ck]==list(range(1,19))
    hits=sum(s["hit"] for s in ck)
    def rate(key):
        a,b=totals[key,0],totals[key,1]
        return f"{a}/{b}（{a/b:.1%}）" if b else "0/0（无可判对）"
    headline=f"6 条轨迹各完成 a/b 两遍，预设观察点命中 {hits}/18。本轮无过关门槛。"
    lines=["# 思维链 v10 小批量","",headline,"","## 校验","",
            *table(("调用","通过/计划","请求","重试","截断","最终未判","解析或服务错误","字段校验错误"),
                  [(k,f'{v["passed"]}/{v["planned"]}',v["requests"],v["retries"],v["truncated"],v["unjudged"],v["errors"],v["format_failures"])
                   for k,v in stats.items()]),"",
            f"Slurm {receipt['job_id']}.{receipt['step_id']}。模型调用阶段 {receipt['seconds']:.2f} 秒，共 {receipt['requests']} 次请求。12 遍分别独立起始。运行后核对固定提示词、请求时序边界和训练集划分。",
            "","## 两遍一致性","",
            *table(("指标","相同/分母"),[(title,rate(k)) for k,title in
                 (("evidence_verdict","句子编号配对后的 verdict"),("table_cells","逐步逐条件状态"),("table_steps","整张条件表状态"),
                  ("targets","整步目标"),("tiers","档位"))]),"",
            f"证据一对一对齐，共配成 {sum(s['matched_evidence'] for s in matrix.values())} 对。两遍均有有效 verdict 才进入 verdict 分母。配对优先相同句子集合，之后按句子集合 Jaccard 和重合数排序。目标比较归一化对象、类型、条件和 what，不使用思考引用。条件表比较状态，证据编号每遍单独分配。",
            "",*table(("机制","两遍都标","任一遍标"),[(k,mechanisms[k,0],mechanisms[k,1]) for k in MECHANISMS]),"",
            "## 位置","",*table(("题目","遍","信念点","证据点","仅直接证据点","沿用步数","有信念未交卷","条件全确认未交卷"),overview),"",
            "证据点要求条件表所有项含 A 均确认；仅直接版本每项至少引用一条已采纳的直接证据。信念点沿用 v8.1 对同一条 v7 R1 候选线的离线判分。与 v8.1 相同，「有证据不交卷」用未交卷且达到信念点作标记，另列只有条件全确认的口径。「信念后核实」沿用答对组的信念点之后、证据点之前或当步。",
            "","## 18 个检查点","",
            *table(("序号","题目","检查","结果","实际"),[(x["id"],x["query_id"],x["check"],"命中" if x["hit"] else "未命中",compact(x["actual"])) for x in ck]),
            "","## 205 a 链与手写参考","",*reference_205(run_a["205"]),"",
            "## 冻结与交付","",
            *table(("文件","SHA-256"),[(f"prompt_v10_{k}.txt",v) for k,v in PROMPTS.items()]+[("CONDITIONS_v10.json",manifest["conditions_sha256"])]),"",
            "- 保留 664/166 冻结划分，6 条均在训练集。候选连续状态使用 v7 B 已应用的冻结 R1 状态，原始 main_candidate 和 excluded 字段一并保存在逐步回执。旧轨迹和 v7 结果保持原哈希。",
            "- A1 只见调用前思考。A2 只见本步返回。B2 见下一轮思考和已编号的证据，只有最后一步可见原轨迹实际交卷。标准答案只在分析器计算信念点和正确线索标志时使用。",
            "- 任一调用用完两次重试仍失败时沿用上一步条件表。通过校验的 B2 裁决仍保留，供后续追踪采纳。不存在采纳凭据的表项不得由断言确认。",
            "- 文件原始回执索引见 RAW_INDEX.json，逐步原始输出与程序状态见 STATE。",""]
    report={**{k:dict(v) for k,v in stats.items()},"planned_steps":170,"actual_requests":receipt["requests"]}
    atomic(root/"REPORT.md","\n".join(lines))
    atomic(root/"STABILITY.json",compact({"per_question":matrix,"totals":{k:[totals[k,0],totals[k,1]]
           for k in ("evidence_verdict","table_cells","table_steps","targets","tiers")},
           "mechanisms":{k:[mechanisms[k,0],mechanisms[k,1]] for k in MECHANISMS}})+"\n")
    atomic(root/"CHECKPOINTS.json",compact({"passed":hits,"total":18,"items":ck})+"\n")
    atomic(root/"VALIDATION.json",compact(report)+"\n")
    print(compact({"checkpoints":hits,"stats":report,
                   "stability":{k:[totals[k,0],totals[k,1]] for k in ("evidence_verdict","table_cells","table_steps","targets","tiers")}}))


if __name__=="__main__":
    summary(Path.cwd(),*(Path(x) for x in sys.argv[1:]))
