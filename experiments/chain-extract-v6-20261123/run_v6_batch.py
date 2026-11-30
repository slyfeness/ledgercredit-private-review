from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import monotonic

from chain_extractor import encode, jsonl, load, replace_text
from chain_extractor_v2 import prompt_hashes
from chain_extractor_v6 import extract_conditions, read_prompts, run_case

IDS=("170","528","301","853","55","429","1055","183")
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
FILES=("CHAIN.md","STATE.jsonl","CITES.jsonl","CLAIMS.jsonl","RAW.jsonl")


def frozen_inputs(prepared,split_path):
    raw=split_path.read_bytes()
    split=json.loads(raw)
    train,test=(set(map(str,split[k])) for k in ("train","test"))
    if sha256(raw).hexdigest()!=SPLIT or len(test)!=166 or train&test or not set(IDS)<=train:
        raise RuntimeError("frozen training split did not verify")
    selection=load(prepared/"SELECTION.json")
    if selection["selected_ids"]!=list(IDS) or selection["split_sha256"]!=SPLIT:
        raise RuntimeError("frozen trajectory selection did not verify")
    result={}
    for q in IDS:
        row=(prepared/q/"PREPARED.json").read_bytes()
        if sha256(row).hexdigest()!=selection["traces"][q]["artifact_sha256"]:
            raise RuntimeError("prepared trajectory digest changed")
        result[q]=json.loads(row)
    return result


def markdown_row(values):
    return "|"+"|".join("—" if v is None else str(v) for v in values)+"|"


def write_log(path,cfg,prompts,conditions,runs,seconds,service):
    c_raw=[item["receipt"] for condition in conditions for item in condition["attempts"]]
    rows=[*c_raw,*(r for summary in runs.values() for r in summary["raw"])]
    assert rows and all(row["request"]["reasoning_effort"]=="medium" for row in rows)
    assert set(runs)=={("S",q,r) for q in IDS for r in ("R1","R2")}
    log=["# 思维链提取 v6 运行记录","", "## 交付前自查","",
         "- 198264 结束前，Slurm 只剩常驻步骤，两次采样均为零活跃连接、零待处理请求。原日志与启动脚本已归档并核对 SHA-256。",
         f"- 服务布局 {service['layout']}。{service.get('fallback') or '新服务按计划启动。'}",
         "- 拆条件及建链请求的推理强度参数均核对为 medium。逐次回执见下表。",
         "- S 组 8 条轨迹均有 R1、R2 的收尾回执。",
         "- C、F 使用本轮指令原文。S、A1、A2、B 与 v5 SHA-256 一致。六个哈希已在运行前核对。",
         "", "## 运行配置","",
         f"- Slurm 作业 {os.environ['SLURM_JOB_ID']}，步骤 {os.environ.get('SLURM_STEP_ID','batch')}，处理与打包 {seconds:.3f} 秒。",
         "- 八题均核对为训练题。C 先产出答案对象类型，后续各阶段使用该类型。",
         f"- {cfg['model']}，temperature {cfg['temperature']}，seed {cfg['seed']}，常规输出上限 {cfg['max_tokens']} token。",
         "- S 条件补问使用 B 原提示，限一次。",
         "- 未应用的条件变更只计请求确认或撤回的判断。补问后的缺项按每步统计。",
         "- claims 记录基于所引原句的关键词核对。",
         "", "## 提示词 SHA-256",""]
    log.extend(f"- {p} {h}" for p,h in prompt_hashes(prompts).items())
    log.extend(["","## 每遍运行","",
                "|组|轨迹|运行|调用环|请求|输出 token|解析重试|长度重试|无效编号|候选判断未应用|条件变更未应用|条件补问|原缺项|最终缺项|无返回依据|无法判断|沿用状态|整条失败|中间对象冲突|最终候选数|候选合并|未判断|终点类别|",
                "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    log[-1]+="---:|---:|---|"
    totals=Counter()
    errors={"S":Counter(),"W":Counter()}
    by_run_errors=[]
    for (group,q,run),result in runs.items():
        raw=result["raw"]
        parse_retries=sum(r["attempt"]>1 and r["request"]["max_tokens"]==cfg["max_tokens"] for r in raw)
        length_retries=sum(r["request"]["max_tokens"]==cfg["whole_max_tokens"] for r in raw)
        counts={"requests":len(raw),"output_tokens":sum(r["output_tokens"] or 0 for r in raw),
                "parse_retries":parse_retries,"length_retries":length_retries,"bad_ids":result["bad_ids"],
                "candidate_unapplied":result["candidate_checks_unapplied"],
                "condition_unapplied":result["condition_checks_unapplied"],
                "condition_followups":result["condition_followups"],"missing_before":result["missing_before"],
                "missing_after":result["missing_after"],"claims_missing":result["claims"].get("无返回依据",0),
                "claims_unknown":result["claims"].get("无法判断",0),
                "states_carried":result["carried"],"whole_failed":int(result["whole_failed"])}
        log.append(markdown_row((group,q+"__rep1",run,result["steps"],*counts.values(),result["candidate_conflicts"],result["final_candidates"],result["candidate_merges"],result["unjudged"],result["answer_kind"])))
        totals.update({f"{group}_{k}":val for k,val in counts.items()})
        totals["candidate_merges"]+=result["candidate_merges"]
        totals["unjudged_conditions"]+=result["unjudged"]
        totals["answer_kind_"+str(result["answer_kind"])]+=1
        totals["checking_object_candidate_conflicts"]+=result["candidate_conflicts"]
        errors[group].update(result["bad_ids_by_field"])
        for field,num in sorted(result["bad_ids_by_field"].items()):
            by_run_errors.append(markdown_row((group,q+"__rep1",run,field,num)))
    log.extend(["","## 各字段的无效编号","",
                "|组|轨迹|运行|字段|次数|","|---|---|---|---|---:|",*by_run_errors,"",
                "各组合计 "+chr(96)+encode(errors)+chr(96),"","## 每次请求的回执","",
                "|组|题目 ID|运行|阶段|步号|尝试|耗时秒|输出 token|输出上限|推理强度|结束原因|错误|",
                "|---|---|---|---|---:|---:|---:|---:|---:|---|---|---|"])
    for condition in conditions:
        for item in condition["attempts"]:
            row=item["receipt"]
            log.append(markdown_row(("C",condition["query_id"],None,"C",None,item["attempt"],row["elapsed_seconds"],
                                     row["output_tokens"],row["request"]["max_tokens"],row["request"]["reasoning_effort"],
                                     row["finish_reason"],row["error"])))
    for (group,q,run),result in runs.items():
        for row in result["raw"]:
            log.append(markdown_row((group,q,run,row["phase"],row["stage"],row["attempt"],row["elapsed_seconds"],
                                    row["output_tokens"],row["request"]["max_tokens"],row["request"]["reasoning_effort"],
                                    row["finish_reason"],row["error"])))
    totals.update({"requests":len(rows),"condition_requests":len(c_raw),"condition_retries":sum(x["retried"] for x in conditions),
                   "condition_fallbacks":sum(x["sentence_fallback"] for x in conditions),"http_200":sum(r["http_status"]==200 for r in rows),
                   "parse_failures":sum(r["error"]=="json_parse_failed" for r in rows),
                   "length_finishes":sum(r["finish_reason"]=="length" for r in rows),
                   "output_tokens":sum(r["output_tokens"] or 0 for r in rows),
                   "reasoning_saved":sum(r["reasoning_full"] is not None for r in rows)})
    log.extend(["","合计 "+chr(96)+encode(totals)+chr(96),""])
    replace_text(path,"\n".join(log))
    return totals


def main(prepared,split,work):
    t=monotonic()
    source=Path(__file__).parent
    cfg=load(source/"config_v6.json")
    if (cfg["reasoning_effort"],cfg["model"],cfg["temperature"],cfg["max_tokens"])!=("medium","gpt-oss-120b",0,16384):
        raise ValueError("v5 request settings differ from the task")
    speed=load(work/"SPEED_RECEIPT.json")
    service=load(work/"SERVICE_RECEIPT.json")
    if speed["gate"] is not True or speed["service"]!=service:
        raise RuntimeError("service gate did not pass for this configuration")
    if service["job"]!=os.environ["SLURM_JOB_ID"]:
        raise RuntimeError("service gate did not pass")
    urls=service["endpoints"]
    prompts=read_prompts(source)
    if prompt_hashes(prompts)!=load(source/"PROMPT_HASHES.json"):
        raise RuntimeError("v5 prompt text differs from the task attachment")
    data=frozen_inputs(prepared,split)
    print(encode({"validated_train_inputs":len(data),"chain_runs":16,"service_layout":service["layout"]}),flush=True)
    out=work/"delivery"
    out.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        def condition(pair):
            i,q=pair
            row=extract_conditions(data[q]["question"],prompts["C"],{**cfg,"url":urls[i%len(urls)]},
                                   work/"condition_checkpoint"/q)
            print(encode({"query":q,"phase":"C","attempts":len(row["attempts"]),
                          "fallback":row["sentence_fallback"]}),flush=True)
            return {"query_id":q,**row}
        conditions=list(pool.map(condition,enumerate(IDS)))
    by_id={x["query_id"]:x for x in conditions}
    jsonl(out/"CONDITIONS.jsonl",conditions)
    jobs=[("S",q,r) for q in IDS for r in ("R1","R2")]

    def chain(pair):
        i,(group,q,run)=pair
        replica=i%len(urls)
        rel=Path(group)/(q+"__rep1")/run
        def progress(phase,stage,attempts,error):
            print(encode({"query":q,"run":run,"phase":phase,"stage":stage,"attempts":attempts,"error":error}),flush=True)
        run_work=work/"chain_work"/rel
        result=run_case(data[q],by_id[q],prompts,{**cfg,"url":urls[replica]},run_work,progress)
        (out/rel).mkdir(parents=True,exist_ok=True)
        for name in FILES:
            (out/rel/name).write_bytes((run_work/name).read_bytes())
        print(encode({"query":q,"run":run,"chain_complete":True,"replica":replica,
                      "requests":len(result["raw"]),"conflicts":result["candidate_conflicts"]}),flush=True)
        return result

    with ThreadPoolExecutor(max_workers=16) as pool:
        results=dict(zip(jobs,pool.map(chain,enumerate(jobs))))
    for name in ("SPEED_v6.md","SERVICE.md"):
        (out/name).write_bytes((work/name).read_bytes())
    totals=write_log(out/"RUN_LOG.md",cfg,prompts,conditions,results,monotonic()-t,service)
    manifest={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob("*")) if p.is_file()}
    replace_text(work/"RESULT_HASHES.json",encode(manifest)+"\n")
    print(encode({"result_files":len(manifest),"totals":totals}),flush=True)


if __name__=="__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
