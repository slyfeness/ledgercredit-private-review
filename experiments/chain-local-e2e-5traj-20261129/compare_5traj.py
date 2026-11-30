"""Score the five fixed aliases with the original DeepSeek blind-panel rules."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

from prepare_e2e import BASE, ROOT, SCRATCH
from qwen_e2e import ALIASES, coverage, read, write

CLS={"有进展":"P","改正":"P","原地打转":"W","重复核实":"W","沿限定走":"E",
     "知错不改":"E","坚持无据候选":"E","无效排除":"E","放过线索":"O","该交没交":"E"}
GROUPS={
    "走错路组":("自加限定","沿限定走","知错不改","坚持无据候选"),
    "排除组":("无效排除",),"遗漏组":("放过线索",),"原地打转组":("原地打转","重复核实"),
    "有进展组":("有进展","改正"),"该交没交":("该交没交",),
}
DISPLAY={"QWEN397B":"Qwen3.5-397B (think)","QWEN27B":"Qwen3.5-27B (think)",
         "DeepSeek":"DeepSeek-Reasoner","M223B":"M2.2.3 Route B"}


def role(mechanisms):
    classes={CLS[x] for x in mechanisms if x in CLS}
    if "P" in classes:
        return "K" if classes & {"E","O"} else "C"
    return "R" if classes & {"E","O","W"} else "K"


def rates(keys, truth, pred, mechanisms):
    labels=set(mechanisms)
    tp=fp=fn=0
    for key in keys:
        a=bool(truth[key]&labels)
        b=bool(pred.get(key,set())&labels)
        tp+=a and b
        fp+=not a and b
        fn+=a and not b
    return {"reference":tp+fn,"predicted":tp+fp,"tp":tp,"fp":fp,"fn":fn,
            "precision":tp/(tp+fp) if tp+fp else None,
            "recall":tp/(tp+fn) if tp+fn else None,
            "f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}


def score(keys, truth, pred, mech):
    compared=[(role(truth[k]),role(pred.get(k,set()))) for k in keys]
    return {"ok":sum(a==b for a,b in compared),"steps":len(keys),
            "flips":sum({a,b}=={"C","R"} for a,b in compared),
            "groups":{name:rates(keys,truth,pred,labels) for name,labels in GROUPS.items()},
            "mechanisms":{name:rates(keys,truth,pred,[name]) for name in mech}}


def direct(path_map):
    by={}
    values={}
    ever=[]
    for alias,path in path_map.items():
        row=read(path)
        values[alias]=row
        if row.get("parsed") is not None:
            ever.append(alias)
            for index,s in enumerate(row["parsed"]["steps"],1):
                by[(alias,int(s.get("step",index)))]=set(s["mechanisms"])
    return by,values,ever


def stats(rows_by_alias, manifest):
    results=list(rows_by_alias.values())
    timings=[r["elapsed"] for r in results if r.get("elapsed") is not None]
    retries=[r.get("retries") for r in results]
    cov={a:coverage(r.get("parsed"),manifest[a]["steps"]) for a,r in rows_by_alias.items()}
    return {"average_elapsed":mean(timings) if timings else None,
            "prompt_tokens":sum(r.get("usage",{}).get("prompt_tokens",0) for r in results),
            "completion_tokens":sum(r.get("usage",{}).get("completion_tokens",0) for r in results),
            "attempt_prompt_tokens":sum(a.get("usage",{}).get("prompt_tokens",0)
                    for r in results for a in r.get("attempts",[])) if all("attempts" in r for r in results) else None,
            "attempt_completion_tokens":sum(a.get("usage",{}).get("completion_tokens",0)
                    for r in results for a in r.get("attempts",[])) if all("attempts" in r for r in results) else None,
            "first_json":sum(r.get("parsed") is not None and r["retries"]==0 for r in results)
                if all(v is not None for v in retries) else None,
            "valid_json":sum(r.get("parsed") is not None for r in results),
            "truncations":sum(r.get("finish_reason")=="length" for r in results),
            "coverage":cov,"missing_steps":sum(len(c["missing"]) for c in cov.values()),
            "extra_steps":sum(len(c["extra"]) for c in cov.values()),
            "duplicate_steps":sum(c["duplicates"] for c in cov.values())}


def markdown(model, rows):
    md=[f"# {model} 五条整轨迹理想链",""]
    def esc(value):
        return str(value).replace("|","\\|").replace("\n"," ")
    for alias in ALIASES:
        data=rows[alias]
        chain=data.get("parsed")
        md.extend([f"## {alias}",""])
        if chain is None:
            md.extend(["该条未得到可解析 JSON。",""])
            continue
        md.extend([f"题目概述：{chain.get('question_summary','')}",f"结果：{chain.get('final_outcome','')}","",
                   "| # | 想做什么 | 拿到什么 | 转折 | 机制 |","|---|---|---|---|---|"])
        for index,row in enumerate(chain["steps"],1):
            cells=(row.get("step",row.get("#",index)),row.get("want",""),row.get("got",""),row.get("turn",""),
                   "、".join(row["mechanisms"]) or "—")
            md.append("| "+" | ".join(map(esc,cells))+" |")
        md.append("")
    return "\n".join(md)


def compare(preflight_only, qwen27=False):
    assert not qwen27 or preflight_only
    manifest=read(ROOT/"INPUT_SHA256.json")
    mech=read(ROOT/"PROMPT_FROZEN.json")["valid_mechanisms"]
    base=read(BASE/"M223_OUTPUTS_10.sealed.json")
    keys=[(a,int(row["step"])) for a in ALIASES for row in base[a]["steps"]]
    assert len(keys)==len(set(keys))==78
    assert keys==[(a,s) for a in ALIASES for s in range(1,manifest[a]["steps"]+1)]
    truth=defaultdict(set)
    with (BASE/"claude_blind_labels.tsv").open(encoding="utf-8-sig",newline="") as handle:
        for row in csv.DictReader(handle,delimiter="\t"):
            if row["trajectory"] in ALIASES:
                key=row["trajectory"],int(row["step"])
                label=row["mechanism"].strip()
                assert key in keys and label in mech,(key,label)
                truth[key].add(label)
    assert truth
    m223b={(a,int(row["step"])):set(row["B"]["mechanisms"]) for a in ALIASES for row in base[a]["steps"]}
    csvs={"DeepSeek":{a:SCRATCH/"deepseek_chains_deepseek-reasoner"/f"blind_{a}.json" for a in ALIASES}}
    models=("QWEN27B",) if qwen27 else () if preflight_only else ("QWEN27B","QWEN397B")
    for prefix in models:
        csvs[prefix]={a:ROOT/prefix/f"{a}.json" for a in ALIASES}
    metrics={"M223B":score(keys,truth,m223b,mech)}
    operational={}
    for model,paths in csvs.items():
        pred,row_by_alias,_=direct(paths)
        metrics[model]=score(keys,truth,pred,mech)
        operational[model]=stats(row_by_alias,manifest)
        if model.startswith("QWEN"):
            (ROOT/f"{model}_5TRAJ_CHAINS.md").write_text(markdown(DISPLAY[model],row_by_alias),encoding="utf8",newline="\n")
    ordered=[m for m in DISPLAY if m in metrics]
    restored=(read(ROOT/"RESTORE_SMOKE.json") if (ROOT/"RESTORE_SMOKE.json").is_file() else None)
    if not preflight_only:
        assert restored and restored["passed"]==restored["expected"]==4
        assert {r["port"] for r in restored["checks"]}=={35223,34003,58405,38875}
    title="# 五条盲标整轨迹对比"+("（27B 阶段结果）" if qwen27 else "（本地推理前的已存基线）" if preflight_only else "")
    text=[title,"",
          "五条固定轨迹共 78 步。Claude 独立盲标作真值。角色和 P/R/F1 沿用 DeepSeek 原盲测评分口径。",
          "空标签步按原口径当作空集合。缺步单独计数，精确率或召回率无分母时显示 N/A。","",
          "| 方法 | 角色一致 | 一致率 | C↔R 判反 | 平均单条秒 | prompt token | completion token | JSON 首次 / 最终成功 | 截断 / 缺步 |",
          "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for method in ordered:
        m=metrics[method]
        s=operational.get(method)
        numbers=(
          f"{s['average_elapsed']:.1f}" if s["average_elapsed"] is not None else "N/A",
          f"{s['prompt_tokens']:,}",f"{s['completion_tokens']:,}",
          (f"{s['first_json']}/5" if s["first_json"] is not None else "N/A")+f" / {s['valid_json']}/5",
          f"{s['truncations']} / {s['missing_steps']}",
        ) if s else ("N/A","N/A","N/A","N/A","0 / 0")
        text.append("| "+" | ".join([DISPLAY[method],f"{m['ok']}/78",f"{100*m['ok']/78:.1f}%",str(m["flips"]),*numbers])+" |")
    text += ["","DeepSeek 缓存有最终结果、耗时及 token 用量，首次请求的重试状态未归档。"
             "表中 token 用量是各轨迹最后一次结果的合计，包含重试的可用用量见机器可读汇总。"
             "M2.2.3 离线 Route B 的耗时与在线整轨迹请求没有可比口径。"]
    def percent(x):
        return f"{100*x:.1f}%" if x is not None else "N/A"
    for kind,title in (("groups","机制组"),("mechanisms","单机制")):
        text += ["",f"## {title} P/R/F1","",
                 "| 项目 | Claude 有 | "+" | ".join(DISPLAY[x] for x in ordered)+" |",
                 "| --- | ---: | "+" | ".join("---" for _ in ordered)+" |"]
        for name in metrics[ordered[0]][kind]:
            data=[metrics[method][kind][name] for method in ordered]
            cols=[" / ".join(percent(d[f]) for f in ("precision","recall","f1")) for d in data]
            text.append("| "+" | ".join([name,str(data[0]["reference"]),*cols])+" |")
    text += ["","## 服务回执",""]
    if restored and not preflight_only:
        handoff=read(ROOT/"HANDOFF_DONE.json")
        idle=read(ROOT/"OLD_HANDOFF_IDLE.json")
        assert idle["shared_lock_held"] and idle["replacement"]==int(handoff["allocation"])
        assert len(idle["idle_checks"])==2
        assert all(rep["running"]==rep["waiting"]==0
                   for check in idle["idle_checks"] for rep in check["replicas"])
        text.append(f"原作业 {idle['allocation']} 在共享锁内两次检查均空闲。"
                    f"新作业 {handoff['allocation']} 在 {handoff['node']} 的原四端口完成 gpt-oss-120b 恢复核验 4/4。")
        compatibility=ROOT/"RESTORE_WRITER_COMPAT.json"
        if compatibility.is_file() and read(compatibility)["original_restored"]:
            text.append("397B 冷启动期间延长了就绪等待。用于写恢复回执的临时批作业兼容处理已逐字节撤销。")
        text += ["","## 逐条运行记录","",
                 "| 方法 | 轨迹 | 秒 | 输入 token | 输出 token | 思考字符 | 结束原因 | 重试 | 缺步 / 重复 / 多步 |",
                 "| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- |"]
        for method in ("QWEN397B","QWEN27B","DeepSeek"):
            for alias,path in csvs[method].items():
                entry=read(path)
                c=operational[method]["coverage"][alias]
                use=entry.get("usage",{})
                values=[DISPLAY[method],alias,entry.get("elapsed"),use.get("prompt_tokens"),
                        use.get("completion_tokens"),entry.get("reasoning_chars"),entry.get("finish_reason"),
                        entry.get("retries"),f"{len(c['missing'])} / {c['duplicates']} / {len(c['extra'])}"]
                text.append("| "+" | ".join("N/A" if v is None else str(v) for v in values)+" |")
    elif qwen27:
        text.append("27B 五条结果已回传。397B 和 gpt-oss-120b 恢复核验仍在执行。")
    else:
        text.append("只读预检时原 gpt-oss-120b 四个端口可访问，Qwen 本地推理与恢复核验待执行。")
    path=ROOT/("COMPARE_5TRAJ_27B.md" if qwen27 else "COMPARE_5TRAJ_PRECHECK.md" if preflight_only else "COMPARE_5TRAJ.md")
    path.write_text("\n".join(text)+"\n",encoding="utf8",newline="\n")
    write(path.with_suffix(".json"),dict(metrics=metrics,operational=operational,restore=restored))
    for k in ordered:
        print(f"{DISPLAY[k]}: {metrics[k]['ok']}/78, C<->R {metrics[k]['flips']}")
    print(path)


if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("--preflight-only",action="store_true")
    parser.add_argument("--qwen27",action="store_true")
    opts=parser.parse_args()
    compare(opts.preflight_only or opts.qwen27,opts.qwen27)

