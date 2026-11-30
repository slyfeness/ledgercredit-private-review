"""Validate v7 receipts and materialize the requested private reports."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import json
import os
import subprocess
import sys
from time import time, monotonic

from chain_extractor import encode, jsonl, load, replace_text
from chain_extractor_v2 import prompt_hashes
from chain_extractor_v3 import scope
from chain_extractor_v4 import prepare_numbered
from chain_extractor_v7 import read_prompts
from extract_v7 import FILES, gate, rows, digest
from mechanisms_v7 import agreed_events, comparison, derive, markdown_table, render_agreement, render_mechanisms

PUBLIC={"README.md","chain_extractor_v3.py","chain_extractor_v6.py","chain_extractor_v7.py",
        "config_v7.json","test_chain_extractor_v7.py","mechanisms_v7.py","test_mechanisms_v7.py",
        *(f"prompt_v7_{phase}.txt" for phase in ("C","S","A1","A2","B","F"))}


def verify_and_scan(work, split_path, root):
    seal, selected=gate(work)
    config=load(root/"config_v7.json")
    hashes=prompt_hashes(read_prompts(root))
    assert hashes==load(root/"PROMPT_HASHES_V7.json")
    assert all(hashes[k]==load(root/"PROMPT_HASHES.json")[k] for k in ("S","A1","B","F"))
    raw_split=split_path.read_bytes()
    assert sha256(raw_split).hexdigest()==selected["split_sha256"]
    split=json.loads(raw_split)
    qids=set(selected["traces"])
    assert len(split["test"])==166 and qids.isdisjoint(map(str,split["test"])) and qids<=set(map(str,split["train"]))
    sources={}
    for q in qids:
        path=work/"prepared"/f"{q}.json"
        assert digest(path)==selected["traces"][q]["prepared_sha256"]
        sources[q]=load(path)
    files={name:(root/name).read_bytes() for name in sorted(PUBLIC)}
    joined=b"\n".join(files.values()).decode("utf-8")
    protected=[]
    for item in sources.values():
        protected.append(item["question"])
        for ring in item["rings"]:
            if ring["type"]=="final" and ring["formal_answer"]!="未交卷":
                protected.append(ring["formal_answer"])
            protected.extend(call["query"] for call in ring.get("calls",[]))
        for chunk in item["quote_sources"]:
            protected.extend(value for field in ("thought","returns") for value in chunk[field])
    condition_rows=rows(work/"CONDITIONS.jsonl")
    assert set(c["query_id"] for c in condition_rows)==qids
    protected.extend(x["text"] for c in condition_rows for x in c["conditions"])
    for text in protected:
        if len(text.strip())>=16:
            assert text not in joined and json.dumps(text,ensure_ascii=False)[1:-1] not in joined, "private text in public files"
    receipt={"files":{name:sha256(raw).hexdigest() for name,raw in files.items()},
             "selected_inputs":len(sources),"checked_text_units":len(protected)}
    replace_text(work/"PUBLIC_SCAN.json",encode(receipt)+"\n")
    return seal,selected,config,hashes,sources,condition_rows


def inspect_case(source, conditions, folder, meta):
    _,steps,_,answer,_=prepare_numbered(source,"S")
    state=rows(folder/"STATE.jsonl")
    raw=rows(folder/"RAW.jsonl")
    cites=rows(folder/"CITES.jsonl")
    claims=rows(folder/"CLAIMS.jsonl")
    assert len(state)==len(steps)+2==meta["steps"]+2
    physical={s["step"]:len({doc["docid"] for call in s["calls"] for doc in call["returned"]
                             if "sentences" in doc}) for s in steps}
    doc_scope={s["step"]:set(s["document_sentences"]) for s in steps}
    ids={r["id"] for r in conditions["conditions"]}
    ordinary=[r["id"] for r in conditions["conditions"] if not r.get("asked")]
    plan={}
    for record in raw:
        if record["phase"]=="A1" and not record["error"] and isinstance(record["parsed"],dict):
            plan[record["stage"]]=record["parsed"].get("plan_match")
    facts=defaultdict(set)
    for record in cites:
        if record["phase"]=="A2" and record["field"]=="new_facts":
            assert set(record.get("conditions",[]))<=ids
            if record["applied"]:
                assert set(record["valid_ids"])<=doc_scope[record["step"]]
                facts[record["step"]].update(record["conditions"])
    claim_counts=Counter(r["step"] for r in claims if r["status"]=="无返回依据")
    answer_scope=scope(answer)
    assert set(state[-1]["answer_ids"])<=set(answer_scope)
    answered=[answer_scope[i] for i in state[-1]["answer_ids"]]
    mech=derive(state,ordinary,physical,meta["strict"],plan,facts,claim_counts,answered,meta["terminal"])
    mech["trajectory_events"]["practical_answer_refs"]=state[-1]["answer_ids"]
    return state,raw,mech


def write_log(path, work, extractor, seal, selection, cfg, hashes, condition_rows, raw_runs, mechanics_time):
    c_receipts=[(c["query_id"],attempt["receipt"]) for c in condition_rows for attempt in c["attempts"]]
    prior=load(work/"CONDITION_STAGE.json")
    scheduler = subprocess.check_output(
        ["sacct","-nP","-j","198387.0,"+extractor["step_id"],"-o","JobID,Start,End,ElapsedRaw,State"],
        env={**os.environ,"TZ":"UTC"},text=True)
    records = {parts[0]:parts[1:] for line in scheduler.splitlines() if (parts:=line.split("|")) and len(parts)==5}
    opened,finished,_,condition_state = records["198387.0"]
    assert condition_state=="COMPLETED" and records[extractor["step_id"]][3]=="COMPLETED"
    start=datetime.fromisoformat(opened).replace(tzinfo=timezone.utc).timestamp()
    c_done=datetime.fromisoformat(finished).replace(tzinfo=timezone.utc).timestamp()
    seal_time=datetime.fromisoformat(seal["committed_utc"].replace("Z","+00:00")).timestamp()
    extracted=datetime.fromisoformat(records[extractor["step_id"]][0]).replace(tzinfo=timezone.utc).timestamp()
    assert start < c_done < seal_time <= extracted
    phase_rows=defaultdict(list)
    for q,row in c_receipts:
        phase_rows["C"].append((q,"—",row))
    for q,run,raw in raw_runs:
        for row in raw:
            phase_rows[row["phase"]].append((q,run,row))

    for phase, seq in phase_rows.items():
        for _,_,row in seq:
            request=row["request"]
            prompt_phase="B" if phase=="B_followup" else phase
            assert (request["reasoning_effort"],request["temperature"],request["max_tokens"],request["model"])==(
                "medium",0,16384,"gpt-oss-120b")
            assert sha256(request["messages"][0]["content"].encode("utf-8")).hexdigest()==hashes[prompt_phase]
    assert len(raw_runs)==80 and extractor["reference_seal"]==seal["commit"]
    assert len(selection["traces"])==40 and len(seal["hashes"])==20
    aggregate=Counter()
    for phase,seq in phase_rows.items():
        for _,_,row in seq:
            aggregate["requests"]+=1
            aggregate["http_200"]+=row["http_status"]==200
            aggregate["json_parse_failures"]+=row["error"]=="json_parse_failed"
            aggregate["length_finishes"]+=row["finish_reason"]=="length"
            aggregate["output_tokens"]+=row["output_tokens"] or 0
            aggregate["reasoning_saved"]+=row["reasoning_full"] is not None
    per_run=[]
    for r in extractor["runs"]:
        per_run.append((r["query_id"]+"__rep1",r["run"],r["replica"],r["steps"],r["requests"],
                        r["bad_ids"],r["invalid_fact_condition_ids"],r["candidate_checks_unapplied"],
                        r["condition_checks_unapplied"],r["condition_followups"],r["missing_before"],r["missing_after"],
                        r["claims"].get("无返回依据",0),r["claims"].get("无法判断",0),r["carried"],
                        r["candidate_conflicts"],r["candidate_merges"],r["final_candidates"],r["answer_kind"]))
        for name in ("bad_ids","invalid_fact_condition_ids","candidate_checks_unapplied","condition_checks_unapplied",
                     "condition_followups","missing_before","missing_after","carried","candidate_conflicts","candidate_merges"):
            aggregate[name]+=r[name]
        aggregate["answer_kind_"+str(r["answer_kind"])]+=1
        aggregate["whole_chain_failures"]+=r["whole_failed"]
    aggregate["condition_retries"]=sum(c["retried"] for c in condition_rows)
    aggregate["condition_fallbacks"]=sum(c["sentence_fallback"] for c in condition_rows)
    aggregate["extraction_parse_retries"]=sum(r["attempt"]>1 for _,_,raw in raw_runs for r in raw)
    aggregate["extraction_length_retries"]=0
    aggregate["extraction_runs"]=len(raw_runs)
    lines=["# 思维链提取 v7 运行记录","","## 交付前自查","",
           f"- 40 条均为训练集轨迹。10 条参考状态在建链前封存于 `{seal['commit']}`，20 个文件哈希一致。",
           "- 所有 40 题拆条件及 80 遍建链请求均验为 medium、temperature 0、输出上限 16,384。使用 198387 的四个独立 TP1 副本，开启 CUDA graph 与前缀缓存。",
           "- 40 条轨迹均有 R1、R2 的起点、全部调用环和终点回执。",
           "- C 和 A2 来自本轮指令原文。S、A1、B、F 与 v6 逐字一致。逐条请求的系统提示均与下列 SHA-256 一致。",
           "", "## 提示词 SHA-256","",*(f"- {k} `{h}`" for k,h in hashes.items()),
           "", "## 耗时","",
           f"- 端到端墙钟约 {time()-start:.2f} 秒，从准备阶段开始到报告生成，包含参考封存等待。",
           f"- 样本准备 {prior['prepare_seconds']:.2f} 秒，拆条件 {prior['conditions_seconds']:.2f} 秒，拆条件结束至参考封存约 {seal_time-c_done:.2f} 秒。",
           f"- 建链步骤 {extractor['step_id']} 为 {extractor['elapsed_seconds']:.2f} 秒，机制计算与导出 {mechanics_time:.2f} 秒。",
           "- 拆条件与建链在已有 Slurm 分配内执行。同一条链固定副本；各条链并行。嵌入正式答案的 F 输入只含轨迹自身提交。"]
    phase_table=[]
    request_log=[]
    for phase,seq in phase_rows.items():
        phase_table.append((phase,len(seq),f"{sum(row['elapsed_seconds'] for _,_,row in seq):.2f}",
                           sum(row["output_tokens"] or 0 for _,_,row in seq),
                           sum(row["error"]=="json_parse_failed" for _,_,row in seq)))
        for q,run,row in seq:
            request_log.append((q,run,phase,row.get("stage","—"),row["attempt"],row["elapsed_seconds"],
                                row["output_tokens"],row["finish_reason"],row["error"]))
    lines+=["","各阶段请求耗时为逐次回执求和。并行运行的请求耗时可重叠。",""]+markdown_table(
        ("阶段","请求数","累计请求秒","输出 token","解析失败"),phase_table)
    lines+=["","## 每遍运行",""]+markdown_table(
        ("轨迹","运行","副本","步数","请求","无效引用编号","无效事实条件编号","候选未应用","条件未应用","条件补问",
         "原缺项","未判断","无返回依据","无法判断","沿用状态","中间对象冲突","候选合并","最终候选数","终点"),per_run)
    lines+=["","## 每个请求回执",""]+markdown_table(
        ("题目 ID","运行","阶段","步","尝试","耗时秒","输出 token","结束原因","错误"),request_log)
    lines+=["","合计 `"+encode(dict(aggregate))+"`",""]
    replace_text(path,"\n".join(lines))
    return dict(aggregate)


def main(work, split, scan_only=False):
    t=monotonic()
    root=Path(__file__).parent
    seal,selected,cfg,hashes,sources,items=verify_and_scan(work,split,root)
    if scan_only:
        return
    extractor=load(work/"EXTRACTION_STAGE.json")
    assert len(extractor["runs"])==80
    condition_rows={r["query_id"]:r for r in items}
    audit=[]
    raw_runs=[]
    out=work/"delivery"
    out.mkdir()
    for q,meta in selected["traces"].items():
        tid=meta["trajectory_id"]
        entry={"trajectory_id":tid,"group":meta["group"]}
        by_run={}
        for run in ("R1","R2"):
            folder=work/"runs"/tid/run
            state, raw, result=inspect_case(sources[q],condition_rows[q],folder,meta)
            entry[run]=result
            by_run[run]=state
            raw_runs.append((q,run,raw))
            target=out/"S"/tid/run
            target.mkdir(parents=True)
            for name in FILES:
                copyfile(folder/name,target/name)
        entry["agreement"]=agreed_events(entry["R1"],entry["R2"])
        entry["comparisons"]={"R1/R2":comparison(by_run["R1"],by_run["R2"],entry["R1"],entry["R2"])}
        if q in selected["references"]:
            refs=rows(work/"REF"/tid/"REF_STATE.jsonl")
            for run in ("R1","R2"):
                entry["comparisons"][run+"/REF"]=comparison(by_run[run],refs,entry[run])
        audit.append(entry)
    for name in ("SAMPLE.md","CONDITIONS.jsonl","REF/SEAL.json"):
        (out/name).parent.mkdir(parents=True,exist_ok=True)
        copyfile(work/name,out/name)
    jsonl(out/"MECHANISMS.jsonl",audit)
    replace_text(out/"MECH_SUMMARY.md",render_mechanisms(audit))
    replace_text(out/"AGREEMENT.md",render_agreement(audit))
    totals=write_log(out/"RUN_LOG.md",work,extractor,seal,selected,cfg,hashes,items,raw_runs,monotonic()-t)
    results={p.relative_to(out).as_posix():digest(p) for p in sorted(out.rglob("*")) if p.is_file()}
    assert len(results)==407
    replace_text(work/"RESULT_HASHES.json",encode(results)+"\n")
    print(encode({"result_files":len(results),"totals":totals}),flush=True)


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),len(sys.argv)>3 and sys.argv[3]=="--scan")
