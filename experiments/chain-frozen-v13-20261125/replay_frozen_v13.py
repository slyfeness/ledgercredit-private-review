"""Recompute the frozen ledger from verified v13.1 STATE without model calls."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic

import ledger_v132 as frozen
from v131_finalize import finish_ledger as baseline_ledger
from v131_input import inputs, prompts_from as baseline_prompts
from v122_inputs import OLD,HOLD
from v113_runner import prepare_returns
from v131_main import mark_chain

EXPECTED_LEDGER="ad83332585d054e654a92014e62a525c62c867affbc140cd8a6ae77af9b6d127"


def digest(data):
    return sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(",",":"))


def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+".part")
    temp.write_text(data,encoding="utf-8",newline="\n")
    temp.replace(path)
    return digest(path.read_bytes())


def from_jsonl(path,sha):
    data=path.read_bytes()
    assert digest(data)==sha,path
    return [json.loads(line) for line in data.splitlines()]


def replay_frozen(record,returns,gold,t_belief):
    # Preserve the original runner's punctuation-only quote guard.
    safe={**record,"steps":[
        {**step,"evidence":[{**ev,"text":""} if ev.get("text") and not frozen.norm(ev["text"]) else ev
                            for ev in step.get("evidence",[])]} for step in record["steps"]]}
    return frozen.run(safe,returns,gold,t_belief)


def display_only(record,derived):
    steps=[]
    for step,out in zip(record["steps"],derived["steps"],strict=True):
        assert step["step"]==out["step"]
        roles=out["excluded_role_only"]
        if roles:
            keep=[e for e in step["excluded"] if not any(frozen.same(e["object"],name) for name in roles)]
            assert len(step["excluded"])-len(keep)==len(roles)
            step={**step,"excluded":keep}
        steps.append(step)
    return {**record,"steps":steps}


def answer_same(x,y):
    return (x is None and y is None) or frozen.same(x,y)


def compare(a,b):
    assert len(a)==len(b)
    rows=[]
    for x,y in zip(a,b,strict=True):
        assert x["step"]==y["step"]
        ta,tb=x["tier"],y["tier"]
        va,vb=x["chain"]["answer"],y["chain"]["answer"]
        rows.append({"step":x["step"],"tier_a":ta,"tier_b":tb,"answer_a":va,"answer_b":vb,
                     "agree":ta==tb and answer_same(va,vb)})
    return rows


def main(control,old_control,source,work):
    start=monotonic()
    assert digest((control/"ledger_v132.py").read_bytes())==EXPECTED_LEDGER
    for i in range(6):
        assert (control/f"prompt_Q{i}.txt").read_bytes()==(old_control/f"prompt_v131_Q{i}.txt").read_bytes()
    assert (control/"ANSWER_TYPES_14.json").read_bytes()==(old_control/"ANSWER_TYPES_14.json").read_bytes()
    baseline_prompts(old_control)
    old,new,meta=inputs(old_control,source)
    conditions=read(source/"CONDITIONS_v131_new.json")
    gold=read(source/"GOLD_NEW.json")["gold"]
    assert set(conditions)==set(gold)=={c["query_id"] for c in new}
    for case in new:
        q=case["query_id"]
        assert conditions[q]["passed"] and meta[q]["t_belief"] is None
        case["conditions"]=conditions[q]["parsed"]["conditions"]
        meta[q]["gold"]=gold[q]

    original=source/"results"
    src_receipt=read(source/"VERIFIED.json")
    src_run=read(source/"RUN_RECEIPT.json")
    assert (src_run["pairs"],src_run["runs"],src_run["stages"],src_run["model_requests"])==(44,88,1038,6798)
    assert len(src_receipt["files"])==220
    root=work/"results_frozen_v13"
    hashes,old_counts,new_counts={},Counter(),Counter()
    comparisons={}
    role_totals=Counter()
    stages=0
    for case in old+new:
        q=case["query_id"]
        tid=case["trajectory_id"]
        _,returns=prepare_returns(case["steps"])
        old_out,new_out,rendered={},{},{}
        for variant in ("a","b"):
            state_path=f"STATE/{tid}/{variant}.jsonl"
            base=from_jsonl(original/state_path,src_receipt["files"][state_path])
            assert [r["step"] for r in base]==[s["step"] for s in case["steps"]]
            record={"query_id":q,"group":case["group"],"conditions":[x["id"] for x in case["conditions"]],
                    "steps":[r["record"] for r in base]}
            ans,belief=(meta[q][k] for k in ("gold","t_belief"))
            baseline=baseline_ledger(deepcopy(record),returns,ans,belief)
            assert json.loads(encode(baseline["steps"]))==[row["derived"] for row in base],(tid,variant)
            outcome=replay_frozen(deepcopy(record),returns,ans,belief)
            old_out[variant]=baseline["steps"]
            new_out[variant]=outcome["steps"]
            rows=[{**row,"derived":derived} for row,derived in zip(base,outcome["steps"],strict=True)]
            assert all({k:v for k,v in r.items() if k!="derived"}=={k:v for k,v in orig.items() if k!="derived"}
                       for r,orig in zip(rows,base,strict=True))
            stages+=len(rows)
            hashes[state_path]=write(root/state_path,"".join(encode(r)+"\n" for r in rows))
            rendered[variant]=frozen.render(display_only(record,outcome),outcome,f"{tid} · {variant}")
            role_totals[variant]+=sum(len(r["excluded_role_only"]) for r in outcome["steps"])
            if variant=="a":
                for out,counts in ((baseline,old_counts),(outcome,new_counts)):
                    for step in out["steps"]:
                        counts.update(set(step["labels"]+step["position"]))
        conf=compare(new_out["a"],new_out["b"])
        before_conf=compare(old_out["a"],old_out["b"])
        name=f"CONFIDENCE/{tid}/CONFIDENCE.jsonl"
        hashes[name]=write(root/name,"".join(encode(r)+"\n" for r in conf))
        for variant in ("a","b"):
            name=f"CHAIN/{tid}/{variant}.md"
            hashes[name]=write(root/name,mark_chain(rendered[variant],conf) if variant=="a" else rendered[variant])
        comparisons[q]={"steps":len(conf),
            "tier":sum(r["tier_a"]==r["tier_b"] for r in conf),
            "answer":sum(answer_same(r["answer_a"],r["answer_b"]) for r in conf),
            "agree":sum(r["agree"] for r in conf),
            "tier_v131":sum(r["tier_a"]==r["tier_b"] for r in before_conf)}

    assert len(hashes)==220 and stages==1038
    groups={}
    for label,ids in (("旧 6 条",OLD),("留出 8 条",HOLD),("新 30 条",tuple(c["query_id"] for c in new))):
        groups[label]={k:sum(comparisons[q][k] for q in ids) for k in ("steps","tier","answer","agree","tier_v131")}
    assert [g["tier"] for g in groups.values()]==[67,47,287]
    assert [g["tier_v131"] for g in groups.values()]==[63,48,287]
    assert role_totals["a"]==60
    assert (old_counts["追已排除"],new_counts["追已排除"],old_counts["放过线索"],new_counts["放过线索"])==(27,3,135,121)

    report=["# 冻结版 v13 离线重算","","## 两遍一致数","",
            "| 分组 | 档位一致 | 答案一致 | 两项均一致 | 低置信 |",
            "|---|---:|---:|---:|---:|"]
    for label,stats in groups.items():
        n=stats["steps"]
        report.append(f"| {label} | {stats['tier']}/{n} | {stats['answer']}/{n} | {stats['agree']}/{n} | {n-stats['agree']}/{n} |")
    report+=["","## a 遍机制标签次数","","| 标签 | v13.1 | 冻结版 v13 |","|---|---:|---:|"]
    for label in sorted(old_counts.keys()|new_counts.keys()):
        report.append(f"| {label} | {old_counts[label]} | {new_counts[label]} |")
    report+=["","## excluded_role_only","","| a 遍 | b 遍 | 合计 |","|---:|---:|---:|",
             f"| {role_totals['a']} | {role_totals['b']} | {role_totals.total()} |",""]
    hashes={f"results_frozen_v13/{key}":value for key,value in hashes.items()}
    hashes["REPORT.md"]=write(work/"REPORT.md","\n".join(report))
    receipt={"model_requests":0,"verified_source_requests":6798,"runs":88,"steps":stages,"ledger_sha256":EXPECTED_LEDGER,
             "groups":groups,"baseline_a":dict(old_counts),"frozen_a":dict(new_counts),"excluded_role_only":dict(role_totals),
             "files":hashes,"seconds":round(monotonic()-start,2)}
    write(work/"REPLAY_RECEIPT.json",encode(receipt)+"\n")
    print(encode({k:v for k,v in receipt.items() if k!="files"}),flush=True)


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
