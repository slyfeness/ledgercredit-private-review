"""Continue v2 from the four original split requests without reissuing them."""
from copy import deepcopy
import json
from pathlib import Path
import re
import sys

from logic import validate_conditions
from prepare import digest, read, require
from run_v2 import Journal, PROMPTS, annotate, log_run, now

# Types adjudicated from each original response's counterfactual type_reason.
# I: removing admits additional candidates; P: little change; F: requested field.
TYPES={"170__rep1":"IIIIIIF","528__rep1":"IIIPII",
       "970__rep1":"FIIIIIIIIII","20__rep1":"IIIIIIIF"}
ENC={"I":"identity","P":"peripheral","F":"field"}


def recover(rows,cases):
    accepted = {}
    for raw in rows:
        tid=raw["trajectory_id"]
        question=next(c["question"] for c in cases if c["trajectory_id"]==tid)
        require(raw["stage"]=="conditions" and raw["attempt"]==1 and
                raw["validation_error"]=="condition_id_or_type", "unexpected_captured_condition_status")
        proposed=deepcopy(raw["parsed"])
        entries=proposed["conditions"]
        require(len(entries)==len(TYPES[tid]),"condition_inventory_drift")
        notes=[]
        for i,(entry,decision) in enumerate(zip(entries,TYPES[tid],strict=True),1):
            require(isinstance(entry["type_reason"],str) and bool(entry["type_reason"].strip()),"missing_original_reason")
            kind=ENC[decision]
            if entry["id"]!=f"c{i}" or entry["type"]!=kind:
                notes.append(f"c{i}:id_type_standardized_from_original_reason")
            entry["id"]=f"c{i}"
            entry["type"]=kind
            text=entry["text"]
            if tid=="20__rep1" and i==4 and text.startswith("that alloy has an annealing"):
                literal=text.replace("that alloy has ","an alloy that has ",1)
                require(question.count(literal)==1,"alloy_original_span")
                entry["text"]=literal
                notes.append("c4:unique_verbatim_source_span")
        if tid=="528__rep1":
            text=question.rsplit(". ",1)[-1].strip()
            require(text.casefold().startswith("what is the artist") and text.endswith("?"),"requested_field_source_span")
            entries.append(dict(id=f"c{len(entries)+1}",text=text,type="field",objects=["artist"],
                                type_reason="Removing this requested field changes what must be returned without admitting additional candidates."))
            notes.append("c7:requested_field_transcribed_from_question")
        checked=validate_conditions(proposed,question)
        case=next(c for c in cases if c["trajectory_id"]==tid)
        accepted[tid]=dict(trajectory_id=tid,question_id=case["question_id"],
                           conditions=checked["conditions"],validation_notes=notes+checked["validation_notes"],
                           status="ok",error=None,initial_validation_error=raw["validation_error"])
    return [accepted[c["trajectory_id"]] for c in cases]


def main(root,url):
    from ledger_grpo.ledgercredit.evidence_judge import request_once

    prior=root/"annotation"
    first=prior/"RAW_JUDGE.jsonl"
    raw=[json.loads(line) for line in first.read_bytes().splitlines()]
    prior_log=(prior/"RUN_LOG.md").read_text(encoding="utf-8")
    require(len(raw)==4 and set(TYPES)=={r["trajectory_id"] for r in raw},"scope")
    require(all(f"{key} {digest(prompt.encode())}" in prior_log for key,prompt in PROMPTS.items()),"prompt_changed")
    cases=read(root/"prepared.json")
    accepted=recover(raw,cases)
    output=root/"delivery"
    output.mkdir(mode=0o700)
    started=now()
    with (output/"RAW_JUDGE.jsonl").open("x",encoding="utf-8") as stream:
        for row in raw:
            stream.write(json.dumps(row,ensure_ascii=False)+"\n")
        j=Journal(url,stream,request_once)
        ct=j.counts["conditions"]
        ct.update(requests=4,first_failed=4,request_seconds=sum(r["elapsed_seconds"] for r in raw))
        j.tallies["conditions"]["condition_id_or_type"]=4
        timing=annotate(cases,output,j,supplied_conditions=accepted)
    previous=re.search(r"^\|conditions\|4\|4\|0\|0\|0\|([\d.]+)\|",prior_log,re.M)
    require(previous is not None,"condition_time_receipt")
    timing["conditions"]+=float(previous[1])
    log_run(output,cases,j,timing,started)
    with (output/"RUN_LOG.md").open("a",encoding="utf-8") as f:
        f.write("\n## 首批条件响应与续跑\n\n")
        f.write("- 首批 197539 共四次拆条件，均返回有效 JSON，但类型或编号未通过枚举校验。\n")
        f.write("- 保留首批原始请求和响应。按已有的反事实理由统一类型与编号，20 的一段引文对齐到题面，528 的请求字段逐字补入。\n")
        f.write("- 后续作业只发首次调用标签、逐轮状态和同实体请求。拆条件请求没有重发。两批使用相同提示词哈希。\n")


if __name__=="__main__":
    main(Path(sys.argv[1]),sys.argv[2])

