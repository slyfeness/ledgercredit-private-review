import collections
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import monotonic

from chain_extractor import encode, execute, jsonl, load, replace_text

REF=("170","528","301","853","55","429")
RUNS=("T0","T03_A","T03_B")

def text_rows(rows):
    names={"start":"起点","call":"调用","final":"终点"}
    sections=["# 主运行思维链",""]
    for r in rows:
        o=r["output"]
        name=names[r["type"]]
        sections.extend([f"## {r['index']}. {name}",""])
        if isinstance(o,dict):
            for k,v in o.items():
                if k not in ("type","stage"):
                    sections.extend([f"**{k}**",v if isinstance(v,str) else encode(v),""])
        else:
            sections.extend([encode(o),""])
    return "\n".join(sections)+"\n"

def summarize(rows):
    a=[item for row in rows for item in row["attempts"]]
    q=collections.Counter(r["audit"]["quote_source"] for r in rows)
    none=sum(not r["audit"]["quote_present"] for r in rows)
    formal=sum(r["audit"]["in_formal_answer"] for r in rows)
    ids=[v for row in rows for entries in row["audit"]["condition_ids"].values() for v in entries]
    return [len(rows),len(a),sum(v["output_tokens"] or 0 for v in a),sum(v["output_tokens"] is None for v in a),
            sum(v["error"]=="json_parse_failed" for v in a),sum(v["attempt"]==2 for v in a),
            sum(row["error"] is not None for row in rows),q["出自本环思考"],q["出自本环返回"],q["都找不到"],
            none,formal,sum(v["exists"] for v in ids),sum(not v["exists"] for v in ids)],a

def deterministic(baseline,repeat):
    diff=[]
    for a,b in zip(baseline,repeat):
        prefix=a["attempts"][-1]["request"]["messages"][1]["content"] == b["attempts"][-1]["request"]["messages"][1]["content"]
        same=a["attempts"][-1]["assistant_content"] == b["attempts"][-1]["assistant_content"]
        ok=a["error"] is None and b["error"] is None
        diff.append({"ring":a["index"],"request_same":prefix,"response_text_same":same if ok else None,
                     "parsed_ring_same":encode(a["output"])==encode(b["output"])})
    return diff

def run(work,url,out):
    source=Path(__file__).parent
    cfg=load(source/"config.json")
    cfg["url"]=url
    cond_prompt=(source/"conditions.txt").read_text(encoding="utf-8")
    prompt=(source/"extract.txt").read_text(encoding="utf-8")
    receipt=load(work/"ref_seal"/"REF_SEAL.json")
    assert len(receipt["commit"])==40
    hashes=load(work/"prepared"/"CONDITION_HASHES.json")
    selection=load(work/"prepared"/"SELECTION.json")
    cases=selection["selected_ids"]
    data={}
    for q in cases:
        d=work/"prepared"/q
        assert sha256((d/"CONDITIONS.json").read_bytes()).hexdigest()==hashes[q]==receipt["hashes"][f"{q}__rep1/CONDITIONS.json"]
        assert sha256((d/"PREPARED.json").read_bytes()).hexdigest()==selection["traces"][q]["artifact_sha256"]
        if q in REF:
            key=f"{q}__rep1/REF_CODEX.jsonl"
            assert sha256((work/"ref_seal"/key).read_bytes()).hexdigest()==receipt["hashes"][key]
        data[q]=(load(d/"PREPARED.json"),load(d/"CONDITIONS.json"))
    out.mkdir(parents=True,exist_ok=True)
    checkpoints=work/"checkpoints"
    started=monotonic()
    def chain(q,name):
        config={**cfg,**cfg["runs"]["T0" if name=="T0_REPEAT" else name]}
        result=execute(*data[q],prompt,config,checkpoints/q/name,on_ring=lambda r:
                       print(encode({"q":q,"run":name,"ring":r["index"],"attempts":len(r["attempts"]),
                                     "error":r["error"]}),flush=True))
        return q,name,result
    tasks=[(q,name) for name in RUNS for q in cases]+[("170","T0_REPEAT")]
    results={}
    with ThreadPoolExecutor(max_workers=24) as pool:
        futures=[pool.submit(chain,q,name) for q,name in tasks]
        for f in futures:
            q,name,rows=f.result()
            results[q,name]=rows

    bl=["# 思维链提取 v1 运行记录","",
        f"- 提取 Slurm 作业 `{os.environ.get('SLURM_JOB_ID','local')}`。六条 Codex 参考链封存提交 `{receipt['commit']}`。",
        f"- 条件拆分 Slurm 作业 `{receipt['condition_job']}`。每题一份条件，全部提取运行与参考链共用。",
        "- 冻结划分含 166 道测试题。689 属于测试集，按中途超长思考类的候选顺序替换为训练集的 183。",
        "- 新文档正文来自下一次实际发送的模型消息。本环并行调用共享同一份历史文档状态，未送入模型的末尾返回保留调用记录。",
        "- 终点允许引用正式答案。引文出处三分类按思考及返回记录，另列同时或仅匹配正式答案的次数。",
        "- INPUTS.jsonl 保存每环共用材料。各运行的完整历史链见 RAW_JUDGE.jsonl 的请求。",
        "- 170 确定性检查逐环比较实际返回的 assistant JSON 文本，并另比对序列化后的整份链。",
        "- 所有确认及未决编号和引文出处仅记录。","",
        "## 提示词与参数","",
        f"- conditions.txt SHA-256 `{sha256(cond_prompt.encode()).hexdigest()}`。",
        f"- extract.txt SHA-256 `{sha256(prompt.encode()).hexdigest()}`。",
        f"- 模型 `{cfg['model']}`，reasoning_effort `{cfg['reasoning_effort']}`，输出上限 {cfg['max_tokens']}。",
        f"- 拆条件 temperature 与 seed `{encode(cfg['condition_run'])}`。提取参数 `{encode(cfg['runs'])}`。",
        "","## 轨迹准备","",
        "|轨迹|终止代码|环|工具调用|末尾未回注|含裁切思考的环|输入异常|",
        "|---|---|---:|---:|---:|---:|---:|"]
    for q in cases:
        m=selection["traces"][q]
        bl.append(f"|{q}__rep1|{m['terminal']}|{m['rings']}|{m['calls']}|{m['not_fed']}|{m['truncated_thoughts']}|{len(m['input_audit'])}|")
    bl.extend(["","## 请求与校验","",
              "|轨迹|运行|环|请求|输出 token|无 token 回执|解析失败|重试|失败环|思考引文|返回引文|未匹配|其中空引文|匹配正式答案|已知编号|未知编号|",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    requests=[]
    ring_audits=[]
    totals=collections.Counter()
    for q in cases:
        dest=out/(q+"__rep1")
        dest.mkdir(exist_ok=True)
        d,cs=data[q]
        jsonl(dest/"INPUTS.jsonl",({"question":d["question"],"numbered_conditions":cs,"ring":p} for p in d["rings"]))
        cond=load(work/"prepared"/q/"CONDITION_RECEIPT.json")["attempts"]
        raw=[{"run":"conditions","ring":None,**a} for a in cond]
        for a in cond:
            requests.append((q,"conditions",None,a))
        for name in (*RUNS, *(("T0_REPEAT",) if q=="170" else ())):
            rows=results[q,name]
            counts,attempts=summarize(rows)
            bl.append("|"+"|".join(map(str,[q+"__rep1",name,*counts]))+"|")
            totals.update({"rings":len(rows),"extract_requests":len(attempts),"parse_failures":counts[4],
                           "retries":counts[5],"failed_rings":counts[6],"output_tokens":counts[2]})
            jsonl(dest/f"CHAIN_{name}.jsonl",(r["output"] for r in rows))
            for r in rows:
                ring_audits.append((q,name,r["index"],r["audit"]))
                for a in r["attempts"]:
                    raw.append({"run":name,"ring":r["index"],"type":r["type"],"stage":r["stage"],
                                "ring_audit":r["audit"],**a})
                    requests.append((q,name,r["index"],a))
        totals["condition_requests"]+=len(cond)
        jsonl(dest/"RAW_JUDGE.jsonl",raw)
        replace_text(dest/"CHAIN_T0.md",text_rows(results[q,"T0"]))
    diff=deterministic(results["170","T0"],results["170","T0_REPEAT"])
    content_same=all(x["response_text_same"] is True for x in diff)
    chain_same=(out/"170__rep1"/"CHAIN_T0.jsonl").read_bytes()==(out/"170__rep1"/"CHAIN_T0_REPEAT.jsonl").read_bytes()
    bl.extend(["","## 170 确定性检查","",
              f"- 每环原始 JSON 文本全相同 `{str(content_same).lower()}`，整份 JSONL 字节相同 `{str(chain_same).lower()}`。",
              f"- 各环记录 `{encode(diff)}`。","","## 逐请求回执","",
              "|轨迹|运行|环|尝试|耗时秒|输出 token|结束原因|错误|",
              "|---|---|---:|---:|---:|---:|---|---|"])
    for q,name,i,a in requests:
        row=[q,name,i,a["attempt"],a["elapsed_seconds"],a["output_tokens"],a["finish_reason"],a["error"]]
        bl.append("|"+"|".join("—" if x is None else str(x) for x in row)+"|")
    bl.extend(["","## 逐环记录","","引文出处及 confirmed/open 编号逐项见对应 RAW_JUDGE.jsonl 中的 ring_audit。","",
               f"- 总计 `{encode(dict(totals))}`。提取与打包墙钟 {monotonic()-started:.3f} 秒。",""])
    replace_text(out/"RUN_LOG.md","\n".join(bl))
    manifest={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest()
              for p in sorted(out.rglob("*")) if p.is_file()}
    replace_text(work/"RESULT_HASHES.json",encode(manifest)+"\n")
    print(encode({"files":len(manifest),"totals":dict(totals),"same_text":content_same,"same_chain":chain_same}),flush=True)

if __name__=="__main__":
    work,url,output=sys.argv[1:]
    run(Path(work),url,Path(output))