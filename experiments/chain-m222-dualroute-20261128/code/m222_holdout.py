"""Export separate raw-recall, precision, and premise review packages."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import random

from m21_metrics import agreement
from m22_audit import GROUPS, row_data, sample_precision
from m22_cohort import verify_seal
from route_a import effective_outcome, project
from rules_m22 import valid_p
from run_v201 import read, save

SEED=20261129
GROUP_MAP={m:g for g,items in GROUPS.items() for m in items}|{"该交没交":"走错路组"}
RAW_FIELDS={"question","conditions","reference_answer","steps"}
STEP_FIELDS={"step","query","docs","before","after","answer"}
FORBIDDEN={"intent","q_verified","q_raw","q","p","g","mechanism","mechanisms","ledger","ledger_after","calls"}


def clean_raw(raw,source):
    assert set(raw)==RAW_FIELDS
    steps=[]
    for clean,original in zip(raw["steps"],source["steps"],strict=True):
        row={k:v for k,v in clean.items() if k in STEP_FIELDS}
        if "before" in original:
            row["before"]=original["before"]
        row["docs"]=[{k:d[k] for k in ("doc","title","date","text","status") if k in d}
                     for d in row.get("docs",[])]
        def inspect(value):
            if isinstance(value,dict):
                assert not FORBIDDEN.intersection(value)
                for x in value.values(): inspect(x)
            elif isinstance(value,(list,tuple)):
                for x in value: inspect(x)
        inspect(row)
        steps.append(row)
    return raw|{"steps":steps}


def cards(path,title,examples):
    out=[f"# {title}",""]
    for x in examples:
        out.extend([f"## {x['example_id']} · {x['dataset']}","","````json",
                    json.dumps(x,ensure_ascii=False,indent=2),"````",""])
    path.write_text("\n".join(out),encoding="utf8",newline="\n")


def tsv(path,examples):
    with path.open("w",encoding="utf8",newline="") as file:
        writer=csv.writer(file,delimiter="\t",lineterminator="\n")
        writer.writerow(("example_id","verdict","reason"))
        writer.writerows((x["example_id"],"","") for x in examples)


def write_precision(precision,pool,rng):
    counts={}
    examples=[]
    for mechanism in GROUP_MAP:
        picked=sample_precision(pool[mechanism],rng,15)
        counts[mechanism]=dict(available=len(pool[mechanism]),sampled=len(picked))
        selected=[x|{"example_id":f"P{index:03d}"} for index,x in enumerate(picked,len(examples)+1)]
        examples.extend(selected)
        cards(precision/(mechanism+".md"),mechanism,selected)
    save(precision/"EXAMPLES.json",examples)
    save(precision/"SAMPLE_COUNTS.json",counts)
    tsv(precision/"judgments.tsv",examples)
    (precision/"bootstrap.py").write_bytes(Path(__file__).with_name("m22_precision_bootstrap.py").read_bytes())
    (precision/"README.md").write_text("请在召回盲标锁定后读取卡片。填入 1（对）或 0（错），再运行 bootstrap.py。"
        "路线 B 的保留阈值为每类实测准确率 70%。\n",encoding="utf8")
    return counts


def write_p(holdout,output,question_groups,rng):
    distribution=Counter()
    pools=defaultdict(list)
    for f in sorted((holdout/"receipts/P").glob("*.json")):
        record=read(f)
        assert record["kind"]=="P"
        attempt=record["attempts"][-1]
        body=json.loads(attempt["request"]["messages"][1]["content"])
        parsed=attempt["parsed"] if not record["error"] else None
        assert parsed is None or valid_p(parsed)
        verdict=parsed["verdict"] if parsed else "未判"
        group=question_groups[body["question"]]
        distribution[verdict]+=1
        if parsed:
            pools[group,verdict].append(dict(dataset=group,cache_key=f.stem,question=body["question"],
                conditions=body["conditions"],reference_answer=body["reference_answer"],premise=body["premise"],
                verdict=verdict,judge_reason=parsed["reason"]))
    for name,g in sorted(pools.items()):
        rng.shuffle(g)
    order=sorted(pools)
    rng.shuffle(order)
    samples=[]
    while len(samples)<20 and any(pools.values()):
        for key in order:
            if len(samples)==20:
                break
            if pools[key]:
                samples.append(pools[key].pop()|{"example_id":f"P{len(samples)+1:02d}"})
    assert len(samples)==min(20,sum(v for k,v in distribution.items() if k!="未判"))
    save(output/"P_EXAMPLES.json",samples)
    cards(output/"P_CARDS.md","前提 P 独立复核",samples)
    tsv(output/"p_judgments.tsv",samples)
    (output/"score_p_audit.py").write_bytes(Path(__file__).with_name("m222_score_p.py").read_bytes())
    return dict(distribution=dict(distribution),sampled=len(samples))


def export(holdout,out):
    manifest=verify_seal(holdout)
    live=read(holdout/"ONLINE_SUMMARY.json")
    replay=read(holdout/"REPLAY.json")
    assert replay["inconsistencies"]==replay["model_requests"]==0 and replay["chains"]==62
    assert live["counts"]["V"].get("calls",0)==0
    src=read(holdout/"INPUTS.internal.json")
    recall=out/"holdout10_blind_recall"
    blind=recall/"BLIND_RAW_10"
    precision=out/"holdout50_precision_audit"
    p_audit=out/"holdout50_p_audit"
    for root in (blind,precision,p_audit):
        root.mkdir(parents=True,exist_ok=True)
    q_groups={}
    sealed={}
    grouped=defaultdict(Counter)
    agreements=defaultdict(Counter)
    pool=defaultdict(list)
    for row,raw,a,b in row_data(holdout,manifest):
        group,tid=row["group"],row["trajectory_id"]
        source=src[group][tid]
        raw=clean_raw(raw,source)
        q_groups[raw["question"]]=group
        outcome=effective_outcome(source,row["outcome"])["status"]
        projections={m:project(source,a,row["outcome"],m) for m in "AB"}
        grouped[group].update(trajectories=1,steps=len(a))
        for route in "AB":
            grouped[group].update(f"{route}_{s['role']}" for s in projections[route])
        if b is not None:
            agreements[group].update(agreement(a,b))
            agreements[group]["trajectories"]+=1
        if row["manual"]:
            alias=f"recall_{len(sealed)+1:02d}"
            save(blind/(alias+".json"),raw)
            sealed[alias]=dict(dataset=group,trajectory_id=tid,
                steps=[{"step":x["step"],"A":x,"B":y} for x,y in zip(projections["A"],projections["B"],strict=True)])
        for i,stage in enumerate(a):
            tags=set(stage["mechanisms"])|({"该交没交"}&set(projections["A"][i]["mechanisms"]))
            for m in sorted(tags):
                selection=projections["A"][i] if m=="该交没交" else projections["B"][i]
                pool[m].append(dict(dataset=group,trajectory_id=tid,outcome=outcome,step=stage["step"],
                    group=GROUP_MAP[m],mechanism=m,question=raw["question"],reference_answer=raw["reference_answer"],
                    conditions=raw["conditions"],context=raw["steps"][max(0,i-2):i+2],q=stage["q_verified"]["discussed"],
                    trigger=[s for s in selection["signals"] if s["mechanism"]==m],p=stage["q_verified"].get("p_calls",[]),
                    active_p=stage["ledger_after"]["premises"]))
    assert Counter(x["dataset"] for x in sealed.values())=={"BCP":4,"SAGE":3,"DSW":3}
    assert len(list(blind.glob("*.json")))==10
    sealed_path=recall/"M222_OUTPUTS_10.sealed.json"
    save(sealed_path,sealed)
    signature=sha256(sealed_path.read_bytes()).hexdigest()
    (recall/"M222_OUTPUTS_10.sha256").write_text(f"{signature}  {sealed_path.name}\n",encoding="ascii")
    (recall/"score_recall.py").write_bytes(Path(__file__).with_name("m222_score_recall.py").read_bytes())
    (recall/"README.md").write_text("先只读取 BLIND_RAW_10。锁定手标后用 score_recall.py 读取 TSV"
        "（trajectory、step、mechanism），然后核对封存输出。\n",encoding="utf8")
    rng=random.Random(SEED)
    stats=write_precision(precision,pool,rng)
    p_stats=write_p(holdout,p_audit,q_groups,rng)
    summary=dict(trajectories=50,paired=12,overlap=manifest["overlap"],calls=live["counts"],
        replay_inconsistencies=0,group_counts=dict(grouped),agreement=dict(agreements),
        precision=stats,recall_count=10,recall_sha256=signature,p=p_stats,manual_status="pending")
    save(out/"HOLDOUT50_SUMMARY.json",summary)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("holdout",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    export(args.holdout,args.output)
