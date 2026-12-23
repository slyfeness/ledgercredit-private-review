"""Build the frozen calibration corpus and completed GRPO replay facts."""
import csv
import hashlib
import json
import os
from pathlib import Path
from credit_facts import trajectory, assign_peers, lines, read, save
from winrate_credit import FROZEN_SEED

ROOT=Path.cwd()
BASE=Path(os.environ["BASE_RUN"])
DS=Path(os.environ["D"])
SOURCE=Path(os.environ["S"])
CAT=read(ROOT/"data"/"catalog.json")

def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def rollout(row,uid):
    stats=row["stats"]
    return trajectory(qid=stats["qid"],uid=uid,rid=stats["request"],reward=stats["reward"],
                      submitted=stats["submitted"],messages=row["messages"],spans=row["rounds"],catalog=CAT)

def build_step(step):
    path=BASE/f"train{step}.jsonl"
    rows=lines(path)
    assert len(rows)==128, (step,len(rows))
    facts=assign_peers([rollout(r,f"GRPO:{step}:{r['stats']['qid']}") for r in rows])
    assert len({r['qid'] for r in facts})==16
    return facts,hash_file(path)

def prepare():
    seed=ROOT/FROZEN_SEED
    source_meta=ROOT/"data"/"seed-ordered-provenance.json"
    if seed.is_file():
        assert read(source_meta)["seed_sha256"]==hash_file(seed)
        return
    cooked=read(SOURCE/"judge_inputs.json")[:3200]
    assert len(cooked)==len({r["uid"] for r in cooked})==3200 and not any(r.get("control") for r in cooked)
    judge={r["uid"]:r for r in cooked}
    changes={}
    with (SOURCE/"CHANGED.tsv").open(encoding="utf-8",newline="") as handle:
        for row in csv.DictReader(handle,delimiter="\t"):
            old=row["old_label"]
            new=row["new_label"]
            assert old in ("False","True") and new in ("False","True") and old!=new
            k=(row["qid"],int(row["rep"]))
            assert k not in changes
            changes[k]=(old=="True",new=="True")
    shortcuts=read(DS/"shortcuts.json")
    info=read(DS/"info.json")
    assert len(info)==200
    info={r["qid"]:r for r in info}
    keep={qid for qid in info if not shortcuts[qid]["hit"]}
    assert len(keep)==102
    history=[]
    ds_sources={}
    for path in sorted((DS/"batches").glob("*.json")):
        for row in read(path)["rows"]:
            stats=row["stats"]
            qid=stats["qid"]
            if qid not in keep:
                continue
            assert info[qid]["titles"]==CAT[qid]["titles"] and info[qid]["question"]==CAT[qid]["question"]
            r=judge[stats["uid"]]
            assert (r["qid"],r["rep"])==(qid,stats["rep"])
            assert r["item"]["reference"]==info[qid]["reference"]
            label=r["label_old"]
            key=(qid,stats["rep"])
            if key in changes:
                assert changes[key][0]==label
                label=changes[key][1]
            history.append(trajectory(qid=qid,uid=f"DS:{qid}",rid=stats["uid"],reward=label,
                submitted=stats["submitted"],messages=row["messages"],spans=row["rounds"],catalog=info,
                references=r["item"]["reference"]))
            ds_sources[str(path)]=None
    assert len(history)==816
    history.sort(key=lambda row:(row["qid"],int(judge[row["rid"]]["rep"])))
    for f in ds_sources:
        ds_sources[f]=hash_file(Path(f))
    grpo_sources={}
    for step in range(1,8):
        fact,h=build_step(step)
        history.extend(sorted(fact,key=lambda row:row["qid"]))
        grpo_sources[step]={"path":str(BASE/f"train{step}.jsonl"),"sha256":h}
    assert len(history)==1712 and len({row["rid"] for row in history})==1712
    assign_peers(history)
    original=ROOT/"data"/"seed.json"
    if original.is_file():
        before={r["rid"]:r for r in read(original)}
        assert before=={r["rid"]:r for r in history},"Frozen rows changed during seed ordering"
    save(seed,history)
    file_sources={str(p):hash_file(p) for p in (DS/"shortcuts.json",DS/"info.json",SOURCE/"judge_inputs.json",SOURCE/"CHANGED.tsv",ROOT/"data"/"catalog.json")}
    save(source_meta,dict(ds_n=816,grpo_n=896,rounds=sum(len(r["rounds"]) for r in history),
                          order=["DS-CMP-02:qID,rep","GRPO:step,qID,original_row"],
                          ds_sources=ds_sources,grpo_sources=grpo_sources,file_sources=file_sources,seed_sha256=hash_file(seed)))
    seed.chmod(0o400)
    source_meta.chmod(0o400)
    print("Frozen seed",len(history),"stages",sum(len(r["rounds"]) for r in history),flush=True)

def replay_facts():
    latest=max(r["step"] for r in lines(BASE/"metrics.jsonl"))
    output=ROOT/"replay"
    for step in range(1,latest+1):
        target=output/f"facts-{step}.json"
        if target.is_file():
            continue
        row,h=build_step(step)
        save(target,{"step":step,"rows":row,"source":str(BASE/f"train{step}.jsonl"),"sha256":h})
        print("Extracted",step,flush=True)
    return latest

if __name__=="__main__":
    prepare()
    if os.getenv("WR_EXTRACT_REPLAY","1")=="1":
        print("Completed GRPO steps snapshot",replay_facts(),flush=True)
