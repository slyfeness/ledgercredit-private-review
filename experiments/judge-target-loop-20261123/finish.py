"""Finish the one unannotated trajectory and reconcile mechanical output fields."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import unicodedata

from annotate import check_call, check_conditions, derived
from prepare import digest, read, require
from run import emit, workflow, PROMPTS

TID="970__rep1"
DATA_FILES=("CONDITIONS.jsonl","CALL_LABELS.jsonl","ROUND_LABELS.jsonl","DERIVED.jsonl")
REPORT_TOTAL=r"总请求 (\d+)，失败 (\d+)，其中 JSON 解析失败 (\d+)。"


def response(receipt):
    choice=receipt["response"]["choices"][0]
    require(choice["finish_reason"]=="stop","incomplete_frozen_response")
    return json.loads(choice["message"]["content"])


def retained(root, case):
    receipt=read(root/"annotation/receipts/conditions"/f"{TID}.json")
    require(receipt["error"]=="condition_span","unexpected_condition_error")
    data=response(receipt)
    bad=[c for c in data["conditions"] if c["text"] not in case["question"]]
    require(len(bad)==1 and bad[0]["id"]=="c5","unexpected_condition_span")
    item=bad[0]
    raw=item["text"]
    require(raw.endswith(".") and case["question"].count(raw[:-1])==1,"nonunique_condition_span")
    item["text"]=raw[:-1]
    check_conditions(data,case["question"])
    return {TID:{"value":data,"status":"ok","error":None}}


def rows(p):
    return [json.loads(line) for line in p.read_bytes().splitlines()]


def canonical_span(text):
    value, ranges = [], []
    for index, char in enumerate(text):
        if char.isspace():
            if value and value[-1] != " ":
                value.append(" ")
                ranges.append((index,index+1))
            continue
        for normalized in unicodedata.normalize("NFKC",char).casefold():
            value.append(normalized)
            ranges.append((index,index+1))
    return "".join(value), ranges


def recover_quote(quote, passages):
    needle = canonical_span(quote)[0].strip()
    if not needle:
        return None
    matches = set()
    for text in passages:
        value, coordinates = canonical_span(text)
        for hit in re.finditer(re.escape(needle),value):
            a,b = hit.span()
            if (a and value[a-1].isalnum() and value[a].isalnum()) or (
                    b<len(value) and value[b-1].isalnum() and value[b].isalnum()):
                continue
            literal=text[coordinates[a][0]:coordinates[b-1][1]]
            if canonical_span(literal)[0].strip()==needle:
                matches.add(literal)
    return matches.pop() if len(matches)==1 else None


def repair_call(label, event, conditions, receipt):
    error=label["error"]
    if error not in ("call_idx","call_quote"):
        return label
    data=response(receipt)
    corrections=[]
    if data["call_idx"]!=event["call_idx"]:
        if type(data["call_idx"]) is not int:
            return label
        data["call_idx"]=event["call_idx"]
        corrections.append("call_idx_from_request")
    quote=data["evidence_quote"]
    if data["outcome"]=="no_info" and (quote is None or isinstance(quote,str) and not quote.strip()):
        if quote != "":
            data["evidence_quote"]=""
            corrections.append("empty_quote")
    elif isinstance(quote,str):
        candidates=[quote.strip(),quote.strip().strip('“”"')]
        candidates.extend(q.removesuffix(".") for q in candidates[:])
        for q in dict.fromkeys(candidates):
            if q and q!=quote and any(q in row["title"] or q in row["snippet"] for row in event["results"]):
                data["evidence_quote"]=q
                corrections.append("verbatim_quote_boundary")
                break
    if isinstance(quote,str) and 0 < len(quote.split()) <= 40 and not any(
            data["evidence_quote"] in row[key] for row in event["results"] for key in ("title","snippet")):
        literal=recover_quote(quote,[row[key] for row in event["results"] for key in ("title","snippet")])
        if literal:
            data["evidence_quote"]=literal
            corrections.append("unique_normalized_verbatim_quote")
    try:
        check_call(data,event["call_idx"],conditions,event["results"])
    except ValueError:
        return label
    require(bool(corrections),"unexplained_call_repair")
    return {**label,**data,"status":"ok","error":None,
            "initial_validation_error":error,"mechanical_repairs":corrections}


def main(root,url):
    initial=root/"annotation"
    supplement=root/"supplement"
    final=root/("verified_annotation" if url else "delivery")
    cases=read(root/"prepared.json")
    case=next(c for c in cases if c["trajectory_id"]==TID)
    base_report=(initial/"RUN_LOG.md").read_text(encoding="utf-8")
    require(all(f"{k} {digest(v.encode())}" in base_report for k,v in PROMPTS.items()),"prompt_fingerprint_mismatch")
    if url:
        from ledger_grpo.ledgercredit.evidence_judge import request_once

        supplement.mkdir(mode=0o700)
        workflow([case],url,supplement,request_once,retained_conditions=retained(root,case))

    outputs={}
    for name in DATA_FILES:
        before=rows(initial/name)
        after=rows(supplement/name)
        outputs[name]=[r for c in cases for r in (after if c["trajectory_id"]==TID else before)
                       if r["trajectory_id"]==c["trajectory_id"]]
    conditions={r["trajectory_id"]:r for r in outputs["CONDITIONS.jsonl"]}
    conditions[TID].update(initial_validation_error="condition_span",mechanical_repairs=["unique_verbatim_span_remove_terminal_period"])
    events={(c["trajectory_id"],e["call_idx"]):e for c in cases for e in c["calls"]}
    repaired=Counter()
    for i,row in enumerate(outputs["CALL_LABELS.jsonl"]):
        tid=row["trajectory_id"]
        if row["error"] not in ("call_idx","call_quote"):
            continue
        idx=row["call_idx"]
        receipt_dir=supplement if tid==TID else initial
        folder=receipt_dir/"receipts/calls"
        fixed=repair_call(row,events[(tid,idx)],{r["id"] for r in conditions[tid]["conditions"]},
                          read(folder/f"{tid}-{idx}.json"))
        outputs["CALL_LABELS.jsonl"][i]=fixed
        repaired.update(fixed.get("mechanical_repairs",[]))

    outputs["DERIVED.jsonl"]=[]
    for c in cases:
        tid=c["trajectory_id"]
        cond=conditions[tid]["conditions"]
        replies=[r for r in outputs["CALL_LABELS.jsonl"] if r["trajectory_id"]==tid]
        rounds=[r for r in outputs["ROUND_LABELS.jsonl"] if r["trajectory_id"]==tid]
        outputs["DERIVED.jsonl"].append({"trajectory_id":tid,"condition_status":conditions[tid]["status"],
            **derived(cond,replies,rounds,c["submitted_answer"]),
            "strict_repeat_I_N_call_indices":c["strict_repeat_I_N"],
            "annotation_complete":all(r["status"]=="ok" for r in replies+rounds)})

    final.mkdir(mode=0o700)
    for name in DATA_FILES:
        emit(final/name,outputs[name])
    second=(supplement/"RUN_LOG.md").read_text(encoding="utf-8")
    counts=[tuple(map(int,re.search(REPORT_TOTAL,s).groups())) for s in (base_report,second)]
    total=[sum(col) for col in zip(*counts,strict=True)]
    full=sum(r["annotation_complete"] for r in outputs["DERIVED.jsonl"])
    details=[f"- {reason} {n}" for reason,n in sorted(repaired.items())]
    if not details:
        details=["- 调用字段无机械修复。"]
    combined=("# 标注运行记录\n\n"
              f"总请求 {total[0]}，失败 {total[1]}，其中 JSON 解析失败 {total[2]}。\n"
              "失败为请求首次格式或协议校验结果，含后来机械修正的条目。\n"
              f"最终可用标签覆盖完整轨迹 {full}/4。\n\n"
              "970__rep1 的 c5 去掉 Judge 多写的末尾句号后，在题面中唯一匹配。"
              "使用保留的首次响应完成对齐。第二个作业仅发出该轨迹首次调用和逐轮标签请求。\n"
              "原始调用的机械修复只改请求索引、空引文形式或能在单个返回片段逐字定位的引文边界。大小写与空白统一后唯一匹配的引文，恢复为实际返回原文。"
              "已产生的逐轮标签保持原样，后恢复的调用不会补发逐轮请求。单目标且明确改变下一步时，程序也记为采纳。\n\n"
              + "\n".join(details) + "\n\n## 首批作业\n\n"
              + re.sub(REPORT_TOTAL,"（汇总计数见上。）",base_report,1)
              + "\n## 补齐 970__rep1\n\n"
              + re.sub(REPORT_TOTAL,"（汇总计数见上。）",second,1))
    (final/"RUN_LOG.md").write_text(combined,encoding="utf-8")


if __name__=="__main__":
    main(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)

