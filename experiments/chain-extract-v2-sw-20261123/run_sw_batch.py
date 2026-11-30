from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import sys
from time import monotonic

from chain_extractor import encode, jsonl, load, replace_text
from chain_extractor_v2 import extract_conditions, prompt_hashes, read_prompts, run_chain
from chain_extractor_whole import run_whole

IDS=("170","528","301","853","55","429","1055","183")
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
FILES=("CHAIN.md","STATE.jsonl","VERIFY.jsonl","RAW.jsonl")


def frozen_inputs(prepared,split_file):
    raw=split_file.read_bytes()
    split=load(split_file)
    train,test=(set(map(str,split[k])) for k in ("train","test"))
    if sha256(raw).hexdigest()!=SPLIT or len(test)!=166 or train&test or not set(IDS)<=train:
        raise RuntimeError("frozen training split did not verify")
    selection=load(prepared/"SELECTION.json")
    if selection["selected_ids"]!=list(IDS) or selection["split_sha256"]!=SPLIT:
        raise RuntimeError("frozen trajectory selection did not verify")
    result={}
    import json
    for q in IDS:
        data=(prepared/q/"PREPARED.json").read_bytes()
        if sha256(data).hexdigest()!=selection["traces"][q]["artifact_sha256"]:
            raise RuntimeError("prepared trajectory digest changed")
        result[q]=json.loads(data)
    return result


def markdown_row(values):
    return "|"+"|".join("—" if v is None else str(v) for v in values)+"|"


def write_log(path,cfg,prompts,conditions,runs,condition_seconds,chain_seconds,source_job):
    log=["# 思维链提取 v2 S/W 运行记录","",
         f"- Slurm 作业 {os.environ.get('SLURM_JOB_ID','local')}，拆条件 {condition_seconds:.3f} 秒，建链与打包 {chain_seconds:.3f} 秒。",
         f"- 复用冻结输入准备作业 {source_job} 的轨迹，重新核对 8 题均属训练集。S/W 共用本轮拆分，两条轨迹每组各两遍。",
         f"- {cfg['model']}，推理强度 {cfg['reasoning_effort']}，temperature {cfg['temperature']}，seed {cfg['seed']}。",
         f"- 常规输出上限 {cfg['max_tokens']} token。W 出现长度截断可用 {cfg['whole_max_tokens']} token 重跑一次。",
         "- 两组用相同的引文校验、候选操作、状态和渲染代码。W 步数或编号不符只记录；无法唯一对应的步沿用之前的状态。",
         "", "## 提示词 SHA-256",""]
    log.extend(f"- {key} {value}" for key,value in prompt_hashes(prompts).items())
    log.extend(["","## 条件拆分","",
                "|题目 ID|请求|解析失败|重试|句子回退|条件条数|最终覆盖率|",
                "|---|---:|---:|---:|---|---:|---:|"])
    requests=[]
    for row in conditions:
        cells=(row["query_id"],len(row["attempts"]),sum(x["receipt"]["error"]=="json_parse_failed"
               for x in row["attempts"]),int(row["retried"]),int(row["sentence_fallback"]),
               len(row["conditions"]),f"{row['validation']['coverage']:.1%}")
        log.append(markdown_row(cells))
        requests.extend(("C",row["query_id"],"—","C",None,item["attempt"],item["receipt"])
                        for item in row["attempts"])
    log.extend(["","## 每遍建链","",
                "|组|轨迹|运行|调用环|请求|输出 token|解析重试|长度重试|引文通过|引文标记|引文丢弃|沿用状态|整条失败|W 步数与编号匹配|",
                "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
    totals=Counter()
    for (group,q,run),result in runs.items():
        raw=result["raw"]
        expanded=lambda r: group=="W" and r["request"]["max_tokens"]==cfg["whole_max_tokens"]
        parse_retries=sum(r["attempt"]>1 and not expanded(r) for r in raw)
        length_retries=sum(expanded(r) for r in raw)
        tokens=sum(r["output_tokens"] or 0 for r in raw)
        step_ok=result["step_check"]["exact_order_and_count"] if group=="W" else None
        failed=int(result.get("whole_failed",False))
        cells=(group,q+"__rep1",run,result["steps"],len(raw),tokens,parse_retries,length_retries,
               *(result["quotes"].get(k,0) for k in ("pass","flag","reject")),result["carried"],failed,step_ok)
        log.append(markdown_row(cells))
        totals.update({f"{group}_requests":len(raw),f"{group}_parse_retries":parse_retries,
                       f"{group}_length_retries":length_retries,f"{group}_states_carried":result["carried"],
                       f"{group}_whole_failed":failed,f"{group}_rcv_tokens":tokens})
        totals.update({f"{group}_quote_{key}":value for key,value in result["quotes"].items()})
        requests.extend((group,q,run,r["phase"],r["stage"],r["attempt"],r) for r in raw)
    log.extend(["","## 每次请求的回执","",
                "|组|题目 ID|运行|阶段|步号|尝试|耗时秒|输出 token|输出上限|结束原因|错误|",
                "|---|---|---|---|---:|---:|---:|---:|---:|---|---|"])
    for group,q,run,phase,stage,i,row in requests:
        log.append(markdown_row((group,q,run,phase,stage,i,row["elapsed_seconds"],row["output_tokens"],
                                row["request"]["max_tokens"],row["finish_reason"],row["error"])))
    totals.update({"requests":len(requests),"condition_requests":sum(r[0]=="C" for r in requests),
                   "condition_retries":sum(row["retried"] for row in conditions),
                   "condition_fallbacks":sum(row["sentence_fallback"] for row in conditions),
                   "parse_failures":sum(r[-1]["error"]=="json_parse_failed" for r in requests),
                   "length_finishes":sum(r[-1]["finish_reason"]=="length" for r in requests),
                   "output_tokens":sum(r[-1]["output_tokens"] or 0 for r in requests),
                   "reasoning_saved":sum(r[-1]["reasoning_full"] is not None for r in requests)})
    log.extend(["","合计 "+chr(96)+encode(totals)+chr(96),""])
    replace_text(path,"\n".join(log))
    return totals


def main(prepared,split,work,url,source_job):
    data=frozen_inputs(prepared,split)
    print(encode({"frozen_training_inputs":len(data),"source_preparation_job":source_job}),flush=True)
    code=Path(__file__).parent
    cfg=load(code/"config_v2_sw.json")
    cfg["url"]=url
    prompts={**read_prompts(code),"W":(code/"prompt_v2_W.txt").read_text(encoding="utf-8")}
    out=work/"delivery"
    out.mkdir(exist_ok=True)
    start=monotonic()
    def conditions(q):
        row=extract_conditions(data[q]["question"],prompts["C"],cfg,work/"condition_checkpoint"/q)
        print(encode({"group":"C","query":q,"attempts":len(row["attempts"]),
                      "fallback":row["sentence_fallback"]}),flush=True)
        return {"query_id":q,**row}
    with ThreadPoolExecutor(max_workers=8) as pool:
        condition_rows=list(pool.map(conditions,IDS))
    jsonl(out/"CONDITIONS.jsonl",condition_rows)
    cond={x["query_id"]:x["conditions"] for x in condition_rows}
    condition_seconds=monotonic()-start
    start=monotonic()
    jobs=[(group,q,run) for group in ("S","W") for q in IDS[:2] for run in ("R1","R2")]
    print(encode({"condition_seconds":round(condition_seconds,3),"chain_runs":len(jobs)}),flush=True)
    def chain(job):
        group,q,run=job
        rel=Path(group)/(q+"__rep1")/run
        path=work/"chain_work"/rel
        if group=="S":
            def progress(phase,stage,attempts,error):
                print(encode({"group":"S","query":q,"run":run,"phase":phase,
                              "stage":stage,"attempts":attempts,"error":error}),flush=True)
            result=run_chain(data[q],cond[q],{k:prompts[k] for k in "CSABF"},cfg,path,progress)
        else:
            result=run_whole(data[q],cond[q],prompts["W"],cfg,path)
        names=(*FILES,"STEP_CHECK.json") if group=="W" else FILES
        (out/rel).mkdir(parents=True,exist_ok=True)
        for name in names:
            (out/rel/name).write_bytes((path/name).read_bytes())
        print(encode({"group":group,"query":q,"run":run,"chain_complete":True,
                      "requests":len(result["raw"]),"whole_failed":result.get("whole_failed",False)}),flush=True)
        return result
    with ThreadPoolExecutor(max_workers=8) as pool:
        results=dict(zip(jobs,pool.map(chain,jobs)))
    totals=write_log(out/"RUN_LOG.md",cfg,prompts,condition_rows,results,condition_seconds,monotonic()-start,source_job)
    manifest={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob("*")) if p.is_file()}
    replace_text(work/"RESULT_HASHES.json",encode(manifest)+"\n")
    print(encode({"result_files":len(manifest),"totals":totals}),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="preflight":
        print(encode({"frozen_training_inputs":list(frozen_inputs(Path(sys.argv[2]),Path(sys.argv[3])))}))
    else:
        prepared,split,work,url,source_job=sys.argv[1:]
        main(Path(prepared),Path(split),Path(work),url,source_job)
