"""Report runtime receipts and per-target diagnostic checkpoints."""
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

from run_v81 import OLD, HOLD, RUNS, digest, load, rows
from summarize_v81 import report, table


def checkpoint(root):
    derived={r["query_id"]:r for r in rows(root/"MECH_V8.jsonl")}
    chains={q:load(root/"COMPACT"/(q+"__rep1")/"R1.json")["stages"] for q in OLD}
    measurements=[]
    def add(q,label,actual,expected,good):
        measurements.append((q,label,str(actual),expected,"命中" if good else "未命中"))
    def pair(q,stage):
        line=chains[q][stage-1]
        scored=derived[q]["R1a"]["stages"][stage-1]
        return [(line["subgoals"][g["index"]-1],g) for g in scored["subgoals"] or []]
    def words(goal):
        return (" ".join((goal["object"],goal["attribute"]))).casefold()
    def field(q,t,desc,predicate,key,good,expected):
        found=[(g["index"],g[key]) for raw,g in pair(q,t) if predicate(words(raw))]
        add(q,f"#{t} {desc}",found,expected,bool(found) and all(good(g) for _,g in found))
    for q,belief in (("170",5),("55",4),("528",2)):
        actual=derived[q]["R1a"]["t_belief"]
        add(q,"信念点",actual,belief,actual==belief)
    for q,expected in (("170",{6,7}),("55",{None})):
        actual=derived[q]["R1a"]["t_evidence"]
        add(q,"证据点",actual,str(expected),actual in expected)
    field("170",6,"季数",lambda s:"season" in s or "季" in s,"answered_before",lambda v:v==5,5)
    field("170",7,"集数",lambda s:"episode" in s or "集" in s,"needed",lambda v:v=="不需要","不需要")
    for t in (12,14,15,16,17):
        def links(link):
            if not link:
                return False
            prior=chains["55"][link["step"]-1]["subgoals"][link["subgoal"]-1]
            return "representation" in words(prior)
        field("55",t,"Representation 期刊",lambda s:"representation" in s,"same_as",links,"链接到先前 Representation 子目标")
    actual=derived["55"]["R1a"]["trajectory_flag"]
    add("55","有证据不交卷",actual,"有证据不交卷",bool(actual and actual["name"]=="有证据不交卷"))
    field("528",8,"Maged Soliman",lambda s:"maged" in s or "soliman" in s,"same_as",lambda v:v is None,"空")
    actual=derived["528"]["R1a"]["stages"][7]["category"]
    add("528","#8 步类别",actual,"不是同一缺口重试",actual is not None and actual!="同一缺口重试")
    field("528",10,"1967–70 年出生的音乐家",lambda s:"1967" in s or "1970" in s,"result",lambda v:v!="找到","不是找到")
    field("231",15,"Vince Staples 父亲服刑年限",lambda s:("staples" in s or "vince" in s or "father" in s or "父" in s)
          and any(k in s for k in ("prison","sentence","年","刑","incarcerat")),"result",lambda v:v!="找到","不是找到")
    field("231",15,"Vince Staples 父亲服刑年限",lambda s:("staples" in s or "vince" in s or "father" in s or "父" in s)
          and any(k in s for k in ("prison","sentence","年","刑","incarcerat")),"answered_before",lambda v:v is None,"空")
    field("266",13,"博客名",lambda s:"blog" in s or "博客" in s,"result",lambda v:v=="只是猜测","只是猜测")
    field("688",8,"Ike Diogu 是否参加多届奥运会",lambda s:"olympic" in s or "奥运" in s,"needed",lambda v:v=="需要","需要")
    report(root,"CHECKPOINTS.md",["# v8.1 检查点","","使用 R1a。无对应子目标时记未命中。","","",
           *table(("题目","检查点","观察","预期","结果"),measurements)])


def runtime(root,v8):
    freeze=load(root/"REF/SEAL.json")
    old=load(v8/"REF/SEAL.json")
    prompts=load(root/"PROMPT_HASHES.json")
    stats=[]
    for name,path in (("留出 A1","A1_RECEIPT.json"),("原 8 条读链","old_RECEIPT.json"),("留出读链及记忆","hold_RECEIPT.json")):
        rec=load(root/path)
        stats.append((name,rec["job_id"],rec["step_id"],rec["planned"]+rec.get("memory",0),
                      rec["requests"]+rec.get("memory_requests",0),rec["unjudged"]+rec.get("memory_unjudged",0),
                      round(rec["seconds"],2)))
    attempts=Counter()
    for name,file_list in (
        ("留出 A1",[p for p in (root/"SUBGOALS").rglob("*.jsonl") if p.parent.name.split("__")[0] in HOLD]),
        ("原读链",[p for p in (root/"READER").rglob("*.jsonl") if p.parent.name.split("__")[0] in OLD]),
        ("留出读链",[p for p in (root/"READER").rglob("*.jsonl") if p.parent.name.split("__")[0] in HOLD]),
        ("记忆",[root/"MEMORY.jsonl"])):
        for p in file_list:
            for row in rows(p):
                for attempt in row["attempts"]:
                    wire=attempt["request"]
                    assert wire["reasoning_effort"]=="medium" and wire["temperature"]==0
                    attempts[name,"请求"]+=1
                    attempts[name,"重试"]+=attempt["attempt"]>1
                    attempts[name,"校验失败"]+=not attempt["schema_valid"]
                    attempts[name,"解析或服务失败"]+=bool(attempt.get("error"))
                    attempts[name,"长度截断"]+=attempt.get("finish_reason")=="length"
    lines=["# v8.1 运行记录","",
           "冻结划分为 664/166，16 个题目均在训练部分。没有重新生成任何 v7 链。",
           f"原 8 条 A1 和参考复用 v8，参考封存 UTC 为 {old['sealed_utc']}。",
           f"留出参考封存 UTC 为 {freeze['sealed_utc']}。读链进程在发请求前复核参考和 A1 的 SHA-256。",
           "Judge 采用共享 198830 上的 gpt-oss-120b 四副本 TP1，medium，temperature 0，输出上限 16,384。",
           "三个提示词原文哈希如下。","",
           *table(("提示词","SHA-256"),list(prompts.items())),"",
           *table(("阶段","分配","步骤","计划","实际请求","未判","阶段秒数"),stats),"",
           *table(("阶段","请求","重试","校验失败","解析或服务失败","长度截断"),
                  [(name,*[attempts[name,k] for k in ("请求","重试","校验失败","解析或服务失败","长度截断")])
                   for name in ("留出 A1","原读链","留出读链","记忆")])]
    probe=root/"PROBE/RECEIPT.json"
    if probe.exists():
        r=load(probe)
        lines+=["",f"探针步骤 {r['job']}.{r['step']}，运行 {r['seconds']:.2f} 秒，服务启动 {r['startup_seconds']:.2f} 秒。完成 {r['requests']} 个请求。",
                "每个点按原 wire 请求保留 seed，四个回执按指定重复采样计数。"]
    elif (root/"PROBE/STATUS.json").exists():
        lines+=["","探针状态 "+str(load(root/"PROBE/STATUS.json")["reason"])]
    stamp=datetime.now(timezone.utc).isoformat()
    lines+=["",f"记录生成 UTC {stamp}。"]
    report(root,"RUN_LOG.md",lines)


if __name__=="__main__":
    import sys
    root=Path.cwd()
    checkpoint(root)
    runtime(root,Path(sys.argv[1]))
