"""Export disjoint M2.2 precision and recall review packets."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import random

from g_v201 import reference_value
from m21_metrics import agreement, score_ruler
from m22_cohort import verify_seal
from m2_run import path_for
from replay_v212 import rows
from run_v201 import read, save

GROUPS={
    "走错路组":("自加限定","沿限定走","知错不改","坚持无据候选"),
    "排除组":("无效排除",), "遗漏组":("放过线索",),
    "原地打转组":("原地打转","重复核实"), "有进展组":("有进展","改正"),
}
BUCKET={m:g for g,names in GROUPS.items() for m in names}
SEED=20261129


def sample_precision(data,rng,n):
    by=defaultdict(list)
    for row in data:
        by[row["dataset"],row["outcome"]].append(row)
    keys=sorted(by)
    rng.shuffle(keys)
    for candidates in by.values():
        rng.shuffle(candidates)
    sample=[]
    counts=Counter()
    while len(sample)<min(len(data),n):
        for key in keys:
            if not by[key] or len(sample)>=n:
                continue
            index=min(range(len(by[key])),key=lambda i:counts[by[key][i]["trajectory_id"]])
            row=by[key].pop(index)
            counts[row["trajectory_id"]]+=1
            sample.append(row)
    return sample


def step_payload(src):
    return {k:src[k] for k in ("step","query","docs","after","answer") if k in src}


def raw_payload(case,conditions,answer):
    # Explicit allowlist. Serialize directly from the independent actor archive.
    return {"question":case["question"],"conditions":[{k:c[k] for k in ("id","text","role") if k in c}
              for c in conditions],"reference_answer":answer,
            "steps":[step_payload(s) for s in case["steps"]]}


def row_data(holdout,cohort):
    inputs=read(holdout/"INPUTS.internal.json")
    gold=read(holdout/"GOLD.internal.json")
    roles={(r["group"],r["qid"]):r["conditions"] for r in read(holdout/"Q0_R0_ROSTER.json")}
    for r in cohort["roster"]:
        g,tid=r["group"],r["trajectory_id"]
        key=(g,tid)
        case=inputs[g][tid]
        assert len(case["steps"])==r["steps"]
        raw=raw_payload(case,roles[g,r["qid"]],reference_value(gold[g][tid]))
        a=rows(path_for(holdout,(*key,"a")))
        assert [s["step"] for s in raw["steps"]]==[s["step"] for s in a]
        b=rows(path_for(holdout,(*key,"b"))) if r["stability"] else None
        yield r,raw,a,b


def export(holdout,publish):
    cohort=verify_seal(holdout)
    replay=read(holdout/"REPLAY.json")
    assert replay["inconsistencies"]==replay["model_requests"]==0 and replay["chains"]==62
    info=read(holdout/"ONLINE_SUMMARY.json")
    assert info["counts"]["V"].get("calls",0)==0
    precision=publish/"holdout50_precision_audit"
    recall=publish/"holdout10_blind_recall"
    raw_dir=recall/"BLIND_RAW_10"
    raw_dir.mkdir(parents=True,exist_ok=True)
    precision.mkdir(parents=True,exist_ok=True)
    totals=defaultdict(Counter)
    pairs=defaultdict(Counter)
    pools=defaultdict(list)
    sealed={}
    for r,raw,a,b in row_data(holdout,cohort):
        g,tid=r["group"],r["trajectory_id"]
        totals[g].update(trajectories=1,steps=len(a))
        totals[g].update("role_"+score_ruler.role(s["mechanisms"]) for s in a)
        totals[g].update("mechanism_"+m for s in a for m in s["mechanisms"])
        if b is not None:
            pairs[g].update(agreement(a,b))
            pairs[g]["trajectories"]+=1
        if r["manual"]:
            pos=len(sealed)+1
            anon=f"recall_{pos:02d}"
            save(raw_dir/(anon+".json"),raw)
            sealed[anon]={"dataset":g,"trajectory_id":tid,
                "steps":[dict(step=s["step"],role=score_ruler.role(s["mechanisms"]),
                         mechanisms=s["mechanisms"],details=s["mechanism_evidence"],ledger=s["ledger_after"],
                         q=s["q_verified"]) for s in a]}
        for i,s in enumerate(a):
            for m in s["mechanisms"]:
                group=BUCKET[m]
                pools[m].append(dict(mechanism=m,group=group,dataset=g,outcome=r["outcome"],trajectory_id=tid,step=s["step"],
                    question=raw["question"],conditions=raw["conditions"],reference_answer=raw["reference_answer"],
                    prior=raw["steps"][max(0,i-2):i],current=raw["steps"][i],next=raw["steps"][i+1:i+2],
                    trigger=[x for x in s["mechanism_evidence"] if x["mechanism"]==m],
                    q_excerpt=s["q_verified"]["discussed"],p_decisions=s["q_verified"].get("p_calls",[]),
                    p_active=s["ledger_after"]["premises"]))
    assert len(sealed)==10 and Counter(x["dataset"] for x in sealed.values())=={"BCP":4,"SAGE":3,"DSW":3}
    assert len(list(raw_dir.glob("recall_*.json")))==10
    save(recall/"M22_OUTPUTS_10.sealed.json",sealed)
    seal=sha256((recall/"M22_OUTPUTS_10.sealed.json").read_bytes()).hexdigest()
    (recall/"README.md").write_text(
        "# 留出 10 条召回盲审\n\n第一阶段只读取 `BLIND_RAW_10/`，逐步独立写出机制标签。"
        "手标锁定后再读取同级封存文件，按五组对照召回率，每组目标 ≥50%。\n\n"
        f"输出封存文件 SHA-256 为 `{seal}`。\n",encoding="utf8")
    rng=random.Random(SEED)
    sample_counts={}
    examples=[]
    for group,names in GROUPS.items():
        for mechanism in names:
            subset=sample_precision(pools[mechanism],rng,15)
            sample_counts[mechanism]={"available":len(pools[mechanism]),"sampled":len(subset),"group":group}
            for row in subset:
                examples.append(row|{"example_id":f"P{len(examples)+1:03d}"})
    save(precision/"EXAMPLES.json",examples)
    save(precision/"SAMPLE_COUNTS.json",sample_counts)
    with (precision/"judgments.tsv").open("w",newline="",encoding="utf8") as handle:
        writer=csv.writer(handle,delimiter="\t",lineterminator="\n")
        writer.writerow(("example_id","verdict","reason"))
        writer.writerows((row["example_id"],"","") for row in examples)
    (precision/"README.md").write_text(
        "# 留出 50 条精度盲审\n\n每个机制分层抽 15 处，样本不足时全取。"
        "请在 `judgments.tsv` 中独立填入 verdict=1 或 0 及理由。标完后运行 `python bootstrap.py`，"
        "脚本按轨迹成簇重抽 2,000 次，并报告各机制和五组的精度区间。\n",encoding="utf8")
    (precision/"bootstrap.py").write_bytes(Path(__file__).with_name("m22_precision_bootstrap.py").read_bytes())
    summary=dict(seed=cohort["seed"],overlap=cohort["overlap"],design_used=False,
        trajectories=50,paired_trajectories=12,inconsistencies=0,model_calls=info["counts"],
        took_seconds=info["elapsed_seconds"],groups=dict(totals),agreement=dict(pairs),
        precision_samples=sample_counts,recall_samples=10,recall_sha256=seal,manual_status="pending")
    save(publish/"HOLDOUT50_SUMMARY.json",summary)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("holdout",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    export(args.holdout,args.output)
