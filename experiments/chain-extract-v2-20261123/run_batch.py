import collections
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import monotonic

from chain_extractor import encode, jsonl, load, replace_text
from chain_extractor_v2 import extract_conditions, prompt_hashes, read_prompts, run_chain

IDS=("170","528","301","853","55","429","1055","183")
CHAIN=IDS[:2]
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"

def inputs(prepared,split_file):
    raw=split_file.read_bytes()
    s=json.loads(raw)
    train,test=(set(map(str,s[k])) for k in ("train","test"))
    if sha256(raw).hexdigest()!=SPLIT or len(test)!=166 or train&test or not set(IDS)<=train:
        raise RuntimeError("frozen training split did not verify")
    selection=load(prepared/"SELECTION.json")
    if selection["selected_ids"]!=list(IDS) or selection["split_sha256"]!=SPLIT:
        raise RuntimeError("v1 trajectory selection did not verify")
    result={}
    for q in IDS:
        data=(prepared/q/"PREPARED.json").read_bytes()
        if sha256(data).hexdigest()!=selection["traces"][q]["artifact_sha256"]:
            raise RuntimeError("prepared trajectory changed since v1")
        result[q]=json.loads(data)
    return result

def run(prepared,split,work,url):
    data=inputs(prepared,split)
    code=Path(__file__).parent
    cfg=load(code/"config_v2.json")
    cfg["url"]=url
    prompts=read_prompts(code)
    out=work/"delivery"
    out.mkdir(exist_ok=True)
    t=monotonic()
    def conditions(q):
        result=extract_conditions(data[q]["question"],prompts["C"],cfg,work/"condition_checkpoint"/q)
        print(encode({"query":q,"phase":"C","attempts":len(result["attempts"]),
                      "sentence_fallback":result["sentence_fallback"],"conditions":len(result["conditions"])}),flush=True)
        return {"query_id":q,**result}
    with ThreadPoolExecutor(max_workers=8) as pool:
        condition_rows=list(pool.map(conditions,IDS))
    cond={x["query_id"]:x["conditions"] for x in condition_rows}
    jsonl(out/"CONDITIONS.jsonl",condition_rows)
    cond_seconds=monotonic()-t
    t2=monotonic()
    jobs=[(q,run) for q in CHAIN for run in ("R1","R2")]
    def chain(job):
        q,run=job
        return run_chain(data[q],cond[q],prompts,cfg,work/"chain_work"/(q+"__rep1")/run,
                         progress=lambda stage,idx,n,error:print(encode({
                             "query":q,"run":run,"phase":stage,"stage":idx,"attempts":n,"error":error}),flush=True))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=dict(zip(jobs,pool.map(chain,jobs)))
    requests=[(q["query_id"],"C","C",None,r["attempt"],r["receipt"]) for q in condition_rows for r in q["attempts"]]
    counts=collections.Counter()
    for (q,run),result in results.items():
        src=work/"chain_work"/(q+"__rep1")/run
        dst=out/(q+"__rep1")/run
        dst.mkdir(parents=True,exist_ok=True)
        for name in ("CHAIN.md","STATE.jsonl","VERIFY.jsonl","RAW.jsonl"):
            (dst/name).write_bytes((src/name).read_bytes())
        counts.update(result["quotes"])
        counts["state_carried_due_to_failure"]+=result["carried"]
        requests.extend((q,run,r["phase"],r["stage"],r["attempt"],r) for r in result["raw"])
    log=["# 思维链提取 v2 运行记录","",
         f"- Slurm 作业 {os.environ.get('SLURM_JOB_ID','local')}，拆条件 {cond_seconds:.3f} 秒，建链与打包 {monotonic()-t2:.3f} 秒。",
         "- 已按冻结划分核对 8 个题目 ID 均属于训练集。对 170、528 各跑 R1 和 R2。",
         f"- {cfg['model']}，推理强度 {cfg['reasoning_effort']}，temperature {cfg['temperature']}，seed {cfg['seed']}，输出上限 {cfg['max_tokens']}。",
         "- 覆盖率按统一大小写、折叠空白后被引文覆盖的非空白字符并集计算。同一句重复引用不重复计入。",
         "- C 最多两次请求，验证失败时第二次附原因。S/A/B/F 对解析失败最多原样重试三次。",
         "- A 的来源核对只在新返回的片段进行。同一引文匹配多个 docid 时，正文列首次匹配，VERIFY.jsonl 保留所有来源。",
         "- B 的标记表示最长连续公共片段覆盖引文至少 80%。渲染和状态更新沿用已经核对的操作。",
         "- 并行返回按 docid 统计文档数。无操作或操作未导致状态变化时，正文写无变化。STATE.jsonl 保留完整状态。",
         "", "## 提示词 SHA-256",""]
    log.extend(f"- {phase} {h}" for phase,h in prompt_hashes(prompts).items())
    log.extend(["","## 条件拆分","",
                "|题目 ID|请求|解析失败|重试|句子回退|条件条数|最终覆盖率|",
                "|---|---:|---:|---:|---|---:|---:|"])
    for r in condition_rows:
        cells=(r["query_id"],len(r["attempts"]),sum(v["receipt"]["error"]=="json_parse_failed" for v in r["attempts"]),
               int(r["retried"]),str(r["sentence_fallback"]).lower(),len(r["conditions"]),f"{r['validation']['coverage']:.1%}")
        log.append("|"+"|".join(map(str,cells))+"|")
    log.extend(["","## 建链","",
                "|轨迹|运行|调用环|请求|输出 token|解析重试|引文通过|引文标记|引文丢弃|因失败沿用状态|摘要超过 30 字|",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for (q,run),r in results.items():
        cells=(q+"__rep1",run,r["steps"],len(r["raw"]),sum(x["output_tokens"] or 0 for x in r["raw"]),
               sum(x["attempt"]>1 for x in r["raw"]),*[r["quotes"].get(x,0) for x in ("pass","flag","reject")],
               r["carried"],r["summaries_over_30"])
        log.append("|"+"|".join(map(str,cells))+"|")
    log.extend(["","## 每次请求的回执","",
                "|题目 ID|运行|阶段|步号|尝试|耗时秒|输出 token|结束原因|错误|",
                "|---|---|---|---:|---:|---:|---:|---|---|"])
    for q,run,phase,stage,i,r in requests:
        cells=(q,run,phase,stage,i,r["elapsed_seconds"],r["output_tokens"],r["finish_reason"],r["error"])
        log.append("|"+"|".join("—" if x is None else str(x) for x in cells)+"|")
    totals={"requests":len(requests),"condition_requests":sum(x[1]=="C" for x in requests),
            "parse_failures":sum(x[-1]["error"]=="json_parse_failed" for x in requests),
            "extraction_parse_retries":sum(x[1]!="C" and x[4]>1 for x in requests),
            "condition_retries":sum(q["retried"] for q in condition_rows),
            "condition_fallbacks":sum(q["sentence_fallback"] for q in condition_rows),
            "output_tokens":sum(x[-1]["output_tokens"] or 0 for x in requests),
            "reasoning_saved":sum(x[-1]["reasoning_full"] is not None for x in requests),**counts}
    log.extend(["","合计 "+chr(96)+encode(totals)+chr(96),""])
    replace_text(out/"RUN_LOG.md","\n".join(log))
    manifest={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob("*")) if p.is_file()}
    replace_text(work/"RESULT_HASHES.json",encode(manifest)+"\n")
    print(encode({"result_files":len(manifest),"totals":totals}),flush=True)

if __name__=="__main__":
    action=sys.argv[1]
    if action=="preflight":
        print(encode({"validated_training_ids":list(inputs(Path(sys.argv[2]),Path(sys.argv[3])))}))
    else:
        prepared,split,work,url=sys.argv[2:]
        run(Path(prepared),Path(split),Path(work),url)
