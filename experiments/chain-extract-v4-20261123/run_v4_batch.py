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
from chain_extractor_v4 import run_case, v4_prompts

IDS=("170","528","301","853","55","429","1055","183")
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
CONDITIONS="c308571c82b1eb1e7dd55436258a2c3bf35436dd406b3f9cd17bd6ef0156692c"
CONDITION_COMMIT="c5fdb44f266f51e6c9d4bb9187ab364c05ad3091"
FILES=("CHAIN.md","STATE.jsonl","CITES.jsonl","CLAIMS.jsonl","RAW.jsonl")


def frozen_inputs(prepared,split_path,condition_path):
    raw=split_path.read_bytes()
    split=json.loads(raw)
    train,test=(set(map(str,split[k])) for k in ("train","test"))
    if sha256(raw).hexdigest()!=SPLIT or len(test)!=166 or train&test or not set(IDS)<=train:
        raise RuntimeError("frozen training split did not verify")
    selection=load(prepared/"SELECTION.json")
    if selection["selected_ids"]!=list(IDS) or selection["split_sha256"]!=SPLIT:
        raise RuntimeError("frozen trajectory selection did not verify")
    raw=condition_path.read_bytes()
    if sha256(raw).hexdigest()!=CONDITIONS:
        raise RuntimeError("condition file does not match the pinned v3 result")
    rows=[json.loads(line) for line in raw.splitlines() if line]
    if [r["query_id"] for r in rows]!=list(IDS):
        raise RuntimeError("frozen condition IDs do not match the selected inputs")
    result={}
    for q in IDS:
        row=(prepared/q/"PREPARED.json").read_bytes()
        if sha256(row).hexdigest()!=selection["traces"][q]["artifact_sha256"]:
            raise RuntimeError("prepared trajectory digest changed")
        result[q]=json.loads(row)
    return result,{r["query_id"]:r["conditions"] for r in rows}


def markdown_row(values):
    return "|"+"|".join("—" if v is None else str(v) for v in values)+"|"


def write_log(path,cfg,prompts,runs,seconds):
    rows=[r for summary in runs.values() for r in summary["raw"]]
    assert rows and all(row["request"]["reasoning_effort"]=="medium" for row in rows)
    assert all(row["phase"]!="C" for row in rows)
    assert set(runs)=={(g,q,r) for g in ("S","W") for q in IDS for r in ("R1","R2")}
    log=["# 思维链提取 v4 运行记录","", "## 交付前自查","",
         "- 每条请求的推理强度参数均为 medium。逐次回执见下表。",
         "- S、W 各有 8 条轨迹的 R1、R2，合计 32 份收尾回执。整条失败见下表。",
         "- S、A1、A2、B、F、W 提示词从本轮指令原文提取。C 沿用 v3 原文。七个 SHA-256 已在运行前核对。",
         "", "## 运行配置","",
         f"- Slurm 作业 {os.environ['SLURM_JOB_ID']}，步骤 {os.environ['SLURM_STEP_ID']}，处理与打包 {seconds:.3f} 秒。",
         f"- 条件沿用 v3 提交 {CONDITION_COMMIT}，SHA-256 {CONDITIONS}。拆条件请求为 0。八题均核对为训练题。",
         f"- {cfg['model']}，temperature {cfg['temperature']}，seed {cfg['seed']}，常规输出上限 {cfg['max_tokens']} token。",
         f"- W 因输出长度截断可用 {cfg['whole_max_tokens']} token 重跑一次。S 条件补问使用 B 原提示，限一次。",
         "- 未应用的条件变更只计请求确认或撤回的判断。补问后的缺项按每步统计。",
         "- claims 记录基于所引原句的关键词核对。",
         "", "## 提示词 SHA-256",""]
    log.extend(f"- {p} {h}" for p,h in prompt_hashes(prompts).items())
    log.extend(["","## 每遍运行","",
                "|组|轨迹|运行|调用环|请求|输出 token|解析重试|长度重试|无效编号|候选判断未应用|条件变更未应用|条件补问|原缺项|最终缺项|无返回依据|无法判断|沿用状态|整条失败|W 步数及编号一致|",
                "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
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
        check=result["step_check"]["exact_order_and_count"] if group=="W" else None
        log.append(markdown_row((group,q+"__rep1",run,result["steps"],*counts.values(),check)))
        totals.update({f"{group}_{k}":val for k,val in counts.items()})
        errors[group].update(result["bad_ids_by_field"])
        for field,num in sorted(result["bad_ids_by_field"].items()):
            by_run_errors.append(markdown_row((group,q+"__rep1",run,field,num)))
    log.extend(["","## 各字段的无效编号","",
                "|组|轨迹|运行|字段|次数|","|---|---|---|---|---:|",*by_run_errors,"",
                "各组合计 "+chr(96)+encode(errors)+chr(96),"","## 每次请求的回执","",
                "|组|题目 ID|运行|阶段|步号|尝试|耗时秒|输出 token|输出上限|推理强度|结束原因|错误|",
                "|---|---|---|---|---:|---:|---:|---:|---:|---|---|---|"])
    for (group,q,run),result in runs.items():
        for row in result["raw"]:
            log.append(markdown_row((group,q,run,row["phase"],row["stage"],row["attempt"],row["elapsed_seconds"],
                                    row["output_tokens"],row["request"]["max_tokens"],row["request"]["reasoning_effort"],
                                    row["finish_reason"],row["error"])))
    totals.update({"requests":len(rows),"condition_requests":0,"http_200":sum(r["http_status"]==200 for r in rows),
                   "parse_failures":sum(r["error"]=="json_parse_failed" for r in rows),
                   "length_finishes":sum(r["finish_reason"]=="length" for r in rows),
                   "output_tokens":sum(r["output_tokens"] or 0 for r in rows),
                   "reasoning_saved":sum(r["reasoning_full"] is not None for r in rows)})
    log.extend(["","合计 "+chr(96)+encode(totals)+chr(96),""])
    replace_text(path,"\n".join(log))
    return totals


def main(prepared,split,condition_path,work):
    t=monotonic()
    data,cond=frozen_inputs(prepared,split,condition_path)
    source=Path(__file__).parent
    cfg=load(source/"config_v4.json")
    cfg["url"]=os.environ["LEDGER_JUDGE_URL"]
    if (cfg["reasoning_effort"],cfg["model"],cfg["temperature"],cfg["max_tokens"],cfg["whole_max_tokens"]) != (
        "medium","gpt-oss-120b",0,16384,32768
    ):
        raise ValueError("v4 settings differ from the requested configuration")
    prompts=v4_prompts(source)
    if prompt_hashes(prompts)!=load(source/"PROMPT_HASHES.json"):
        raise ValueError("v4 prompt text differs from the pinned task files")
    jobs=[(group,q,run) for group in ("S","W") for q in IDS for run in ("R1","R2")]
    print(encode({"resident_job":os.environ["SLURM_JOB_ID"],"step":os.environ["SLURM_STEP_ID"],
                  "frozen_training_inputs":len(data),"frozen_conditions_sha256":CONDITIONS,"chain_runs":len(jobs)}),flush=True)
    out=work/"delivery"
    out.mkdir(exist_ok=True)

    def chain(job):
        group,q,run=job
        rel=Path(group)/(q+"__rep1")/run
        def progress(phase,stage,attempts,error):
            print(encode({"group":group,"query":q,"run":run,"phase":phase,"stage":stage,
                          "attempts":attempts,"error":error}),flush=True)
        run_work=work/"chain_work"/rel
        result=run_case(data[q],cond[q],prompts,cfg,run_work,group,progress)
        files=(*FILES,"STEP_CHECK.json") if group=="W" else FILES
        (out/rel).mkdir(parents=True,exist_ok=True)
        for name in files:
            (out/rel/name).write_bytes((run_work/name).read_bytes())
        print(encode({"group":group,"query":q,"run":run,"chain_complete":True,"requests":len(result["raw"]),
                      "whole_failed":result["whole_failed"],"condition_followups":result["condition_followups"]}),flush=True)
        return result

    with ThreadPoolExecutor(max_workers=24) as pool:
        results=dict(zip(jobs,pool.map(chain,jobs)))
    totals=write_log(out/"RUN_LOG.md",cfg,prompts,results,monotonic()-t)
    manifest={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest()
              for p in sorted(out.rglob("*")) if p.is_file()}
    replace_text(work/"RESULT_HASHES.json",encode(manifest)+"\n")
    print(encode({"result_files":len(manifest),"totals":totals}),flush=True)


if __name__=="__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
