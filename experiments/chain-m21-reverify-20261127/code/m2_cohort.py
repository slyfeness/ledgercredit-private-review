"""Construct and seal the predeclared blind cohort without calling any service."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import random
import re
import unicodedata

from run_v201 import read, save

BASE=Path("/file_storage01/home/weiyu/lanyi")
NATURAL=BASE/"projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124"
SAGE_DATA=BASE/"projects/新实验/data/long_pilot/sage"
DSW=BASE/"projects/deepsearch-world-pilot"
DSW_RUN=DSW/"pilot-184534"
BCP_SPLIT=BASE/"projects/ledger-grpo-pilot/chain-v11-20261124-89561ca1/split.json"
SAGE_TEST=SAGE_DATA/"10turn_2to5_steps_gemini-2.5-flash_e5_top3_10turn_best_of_2_to_7_300_samples_each_test.parquet"
DSW_TEST=BASE/"datasets/long-horizon-benchmarks-20261111/deepsearch-world/test_v1.jsonl"
DSW_TEST_DIGEST="fbbed24cb3a4b281a963eca542dda95e71379442900ef0d3a21f9d0b35db3c09"
DEV_DIGEST="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"
SEED=20261127
COUNTS={"BCP":24,"SAGE":18,"DSW":18}
SOURCES={"BCP":NATURAL/"natural_search/BrowseCompPlus/trajectories",
         "SAGE":NATURAL/"natural_sage_sci/SAGE/trajectories","DSW":DSW_RUN/"trajectories"}
NAMES={"BCP":"BrowseCompPlus","SAGE":"SAGE"}


def digest(path):
    with path.open("rb") as f:
        from hashlib import file_digest
        return file_digest(f,"sha256").hexdigest()


def question_hash(text):
    assert isinstance(text,str) and text.strip()
    return sha256(" ".join(unicodedata.normalize("NFKC",text).casefold().split()).encode()).hexdigest()


def qid_of(name):
    return name.split("__rep",1)[0]


def parse_line(path):
    with path.open("rb") as f:
        return [json.loads(l) for l in f if l.strip()]


def safe_path(group,path):
    assert path.parent==SOURCES[group]
    roots={"DSW":(DSW/"pilot-184141/trajectories",),
           "SAGE":(NATURAL/"sage_pause_recovery/CPU_TERMINALS_V2/SAGE/trajectories",)}
    allowed=(SOURCES[group],*roots.get(group,()))
    if path.is_symlink():
        ref=path.readlink()
        if not ref.is_absolute():
            ref=path.parent/ref
        assert any(ref.is_relative_to(root) for root in allowed) and ".." not in ref.parts and ref.name==path.name
    resolved=path.resolve(strict=True)
    assert any(resolved.is_relative_to(root) for root in allowed) and "DeepSearchWorld" not in resolved.parts
    return resolved


def exclusion_sets(dev_path, sage_dev_path):
    from pyarrow.parquet import ParquetFile
    assert digest(dev_path)==DEV_DIGEST
    assert digest(DSW_TEST)==DSW_TEST_DIGEST
    dev=read(dev_path)
    assert sum(map(len,dev.values()))==50
    dev_h={question_hash(r["question"]) for data in dev.values() for r in data.values()}
    dev_bcp={qid_of(q) for k in ("BCP10","V31") for q in dev[k]}
    assert len(dev["BCP10"])+len(dev["V31"])==36
    dev_dsw={qid_of(q) for q in dev["DSW7"]}
    assert len(dev_dsw)==7
    old_sage=read(sage_dev_path)["records"]
    dev_sage={str(r["source_id"]) for k,r in old_sage.items() if k in dev["SAGE7"]}
    # Historical references can include a different display key for the same source.
    if len(dev_sage)<7:
        dev_sage.update(str(r["source_id"]) for k,r in old_sage.items()
                        if any(k.endswith(q) or q.endswith(k) for q in dev["SAGE7"]))
    assert len(dev_sage)==7,(len(dev_sage),len(dev["SAGE7"]))
    splits=read(BCP_SPLIT)
    train=set(map(str,splits["train"]))
    test=set(map(str,splits["test"]))
    assert (len(train),len(test))==(664,166) and not train&test
    parq=ParquetFile(SAGE_TEST)
    identity_cols=["question"]+[c for c in ("source_id","id") if c in parq.schema_arrow.names]
    test_sage_hash,test_sage_ids=set(),set()
    row_index=0
    for data in parq.iter_batches(columns=identity_cols):
        for r in data.to_pylist():
            test_sage_hash.add(question_hash(r["question"]))
            test_sage_ids.update(str(r[k]) for k in identity_cols[1:] if r[k] is not None)
            test_sage_ids.add(f"{SAGE_TEST.name}:{row_index}")
            row_index+=1
    assert row_index==parq.metadata.num_rows
    dsw_data=parse_line(DSW_TEST)
    assert len(dsw_data)==377
    test_dsw_ids={str(r["id"]) for r in dsw_data}
    test_dsw_hash={question_hash(r["prompt"]) for r in dsw_data}
    return dict(dev_h=dev_h,dev_bcp=dev_bcp,dev_sage=dev_sage,dev_dsw=dev_dsw,train=train,test=test,
                sage_ids=test_sage_ids,sage_h=test_sage_hash,dsw_ids=test_dsw_ids,dsw_h=test_dsw_hash,
                sage_rows=row_index,sage_native_id_columns=identity_cols[1:])


def obj(x):
    return json.loads(x) if isinstance(x,str) and x else x or {}


def segments(value,prefix):
    if not value:
        return []
    # Keep the original whitespace so the human-review export can restore exact text.
    parts=re.split(r"(?<=[.!?。])(?=\s)|(?<=\n)(?=\S)",value)
    return [dict(id=f"{prefix}{i+1}",text=text) for i,text in enumerate(parts) if text]


def thoughts(round_):
    return "\n".join(x for x in ((round_ or {}).get("reasoning_content"),(round_ or {}).get("content"))
                     if isinstance(x,str) and x)


def return_docs(event,kind,args):
    if "raw_mcp_response" in event and event["raw_mcp_response"]:
        raw=event["raw_mcp_response"]
        payload=obj(raw["content"][0]["text"]) if raw.get("content") and not raw.get("isError") else {}
    else:
        raw=event.get("observation") or event.get("exact_result")
        # Some archived tool failures supply a plain-text status with no document records.
        if isinstance(raw,str) and not raw.lstrip().startswith(("{","[")):
            return []
        payload=obj(raw)
    if kind=="open":
        if not isinstance(payload,dict) or not payload.get("text"):
            return []
        ident=args.get("docid",args.get("doc_id"))
        offset=payload.get("offset",payload.get("start",args.get("offset",args.get("start",0))))
        return [dict(doc=f"{ident}@{offset}",title=payload.get("title") or str(ident),text=payload["text"])]
    entries=payload if isinstance(payload,list) else payload.get("results",[])
    output=[]
    for row in entries or []:
        text=row.get("snippet") or row.get("caption") or row.get("text")
        ident=row.get("docid",row.get("doc_id"))
        if ident is None or not isinstance(text,str) or not text.strip():
            continue
        match=re.search(r"(?im)^title:\s*(.*)$",text)
        output.append(dict(doc=str(ident),title=row.get("title") or (match[1] if match else text[:80]),text=text))
    return output


def convert(group,tid,raw,terminal,question):
    meta=raw["metadata"]
    assert meta["model"].split("/")[-1]=="Qwen3.5-9B",tid
    assert terminal["status"]==meta["terminal_status"],tid
    ident=meta.get("task",{}).get("query_id",qid_of(meta.get("id",tid)))
    assert str(ident)==qid_of(tid),(group,tid,ident)
    rounds=sorted(raw["rounds"],key=lambda x:x["round_id"])
    per_round=defaultdict(list)
    submit={}
    for event in sorted(raw["tool_events"],key=lambda e:(e["round_id"],e.get("tool_ordinal",0),e.get("event_id",0))):
        name=event["tool_name"]
        args=obj(event["exact_arguments"])
        if isinstance(args.get("query"),str) and args["query"].strip():
            per_round[event["round_id"]].append((args["query"],return_docs(event,"search",args)))
        elif name.rsplit("-",1)[-1]=="open" and (doc:=args.get("docid",args.get("doc_id"))) is not None:
            offset=args.get("offset",args.get("start",0))
            per_round[event["round_id"]].append((f"open {doc} offset {offset}",return_docs(event,"open",args)))
        elif name in {"submit_answer","final_answer"} or name.rsplit("-",1)[-1]=="answer":
            answer=args.get("answer")
            if answer is not None:
                submit[event["round_id"]]=str(answer)
    if not per_round:
        return []
    seen={}
    steps=[]
    for i,r in enumerate(rounds):
        rid=r["round_id"]
        if rid not in per_round:
            continue
        n=len(steps)+1
        docs={}
        for _,pack in per_round[rid]:
            for d in pack:
                docs.setdefault(d["doc"],d)
        current=[]
        for ident,d in docs.items():
            if ident not in seen:
                current.append(d|{"status":"新"})
                seen[ident]=[]
            else:
                current.append(dict(doc=ident,title=d["title"],status=f"第 {'、'.join(map(str,seen[ident]))} 步见过"))
            seen[ident].append(n)
        nxt=rounds[i+1] if i+1<len(rounds) else None
        step=dict(step=n,round_id=rid,query=[q for q,_ in per_round[rid]],before=segments(thoughts(r),"P"),
                  after=segments(thoughts(nxt),"N"),docs=current)
        steps.append(step)
    assert len(steps)==len(per_round),tid
    final=meta.get("final_answer") or terminal.get("final") or next(iter(reversed(submit.values())),None)
    if not final and terminal["status"] in {"MODEL_FINAL_STOP","FINAL_ANSWER","FINAL_ANSWER_STOP"}:
        final=rounds[-1].get("content")
    if isinstance(final,list):
        final="\n".join(map(str,final))
    if isinstance(final,str) and final.strip():
        steps[-1]["answer"]=segments(final,"ANS")
    return steps


def grade_natural(group):
    folder=NATURAL/"EVALUATION_ONLY"/NAMES[group]
    grades={}
    for p in sorted(folder.glob("PREGRADES*.json")):
        for row in read(p):
            state=row.get("state")
            if state in ("C","W","N"):
                grades[row["run_id"]]=state
    for p in sorted(folder.glob("MANUAL_DECISIONS*.jsonl")):
        for row in parse_line(p):
            state=row["state"]
            if state in ("C","W","N"):
                grades[row["run_id"]]=state
    return grades


def question_from(group,raw,ref):
    if group=="DSW":
        return ref["question"]
    if group=="SAGE":
        return raw["metadata"]["source_question"]
    first=raw["rounds"][0]
    return next(m["content"] for m in first["actor_visible_messages"] if m["role"]=="user")


def identities(group,qid,ref):
    if group=="SAGE":
        loc=ref["source_locator"]
        name=Path(loc["file"]).name
        assert name.endswith("_train.parquet") and loc["file"]==name
        idx=int(loc["row_index"])
        assert idx>=0 and int(qid.rsplit("_",1)[1])==idx
        return {qid,f"{name}:{idx}",f"sage_row_{idx}"}
    if group=="DSW":
        assert Path(ref["source_file"]).name in {"train.jsonl","train_v1.jsonl"}
        return {qid,str(ref["source_id"])}
    return {qid}


def allowed(group,qid,ref,sets):
    ids=identities(group,qid,ref)
    if group=="BCP":
        return qid in sets["train"] and qid not in sets["test"]|sets["dev_bcp"]
    if group=="SAGE":
        return not (ids & (sets["sage_ids"]|sets["dev_sage"]))
    return not (ids & (sets["dsw_ids"]|sets["dev_dsw"]))


def excluded_hashes(group,sets):
    return sets["dev_h"] | (sets["sage_h"] if group=="SAGE" else sets["dsw_h"] if group=="DSW" else set())


def candidate(group,path,gold,grades,sets):
    tid=path.name
    qid=qid_of(tid)
    if qid not in gold or not allowed(group,qid,gold[qid],sets):
        return None
    path=safe_path(group,path)
    terminal=read(path/"TERMINAL.json")
    if terminal["status"]=="EMPTY_MODEL_STOP":
        return None
    if group=="DSW":
        verdict=read(DSW_RUN/"verdicts"/f"{tid}.json")
        assert verdict["run_id"]==tid and str(verdict["id"])==qid and type(verdict["correct"]) is bool
        state="C" if verdict["correct"] else "W"
    else:
        state=grades.get(terminal.get("run_id",tid))
        if state not in ("C","W","N"):
            return None
    raw=read(path/"trajectory.json")
    ref=gold[qid]
    question=question_from(group,raw,ref)
    signature=question_hash(question)
    if signature in excluded_hashes(group,sets):
        return None
    if group in NAMES:
        assert sha256(question.encode()).hexdigest()==ref["question_sha256"],tid
    steps=convert(group,tid,raw,terminal,question)
    if not steps or group=="BCP" and len(steps)<2:
        return None
    final="".join(s["text"] for s in steps[-1].get("answer",[]))
    assert state!="C" or bool(final),tid
    if not final and state=="W":
        state="N"
    assert ref["answers"]
    return dict(group=group,trajectory_id=tid,qid=qid,source_ids=sorted(identities(group,qid,ref)),
                question_sha256=signature,steps=len(steps),outcome=state,stop=terminal["status"],
                archive=dict(question=question,steps=steps,final_answer=final,stop_reason=terminal["status"]),
                gold=ref["answers"])


def stratified(group,paths,gold,grades,sets,*,quota=None,allow_shortage=True):
    threshold=10 if group=="BCP" else 8
    quotas={(c,l):quota if quota is not None else 6 if group=="BCP" else 4 if l else 5
            for c,l in product((True,False),repeat=2)}
    expected=sum(quotas.values())
    selected,spares=[],[]
    seen=set()
    for path in paths:
        qid=qid_of(path.name)
        if qid in seen:
            continue
        row=candidate(group,path,gold,grades,sets)
        if row is None:
            continue
        key=(row["outcome"]=="C",row["steps"]>=threshold)
        if quotas[key] and row["outcome"]!="N":
            seen.add(qid)
            selected.append(row)
            quotas[key]-=1
        else:
            spares.append(row)
        if not any(quotas.values()):
            break
    shortage={str(k):v for k,v in quotas.items() if v}
    if shortage:
        assert allow_shortage,(group,shortage)
        for row in sorted(spares,key=lambda r:(r["steps"]<threshold,r["outcome"]=="C")):
            if row["qid"] not in seen:
                selected.append(row)
                seen.add(row["qid"])
            if len(selected)==expected:
                break
    assert len(selected)==expected,(group,len(selected),shortage)
    if group=="SAGE":
        assert sum(r["steps"]>=8 for r in selected)>=8
    return selected,shortage


def dsw_pick(paths,gold,sets):
    valid=defaultdict(list)
    for path in paths:
        row=candidate("DSW",path,gold,None,sets)
        if row:
            valid[row["qid"]].append(row)
    assert len(valid)==9,(len(valid),len(sets["dev_dsw"]))
    picks=[]
    for group in valid.values():
        choices=[pair for pair in combinations(group,2) if
                 (pair[0]["outcome"]=="C")!=(pair[1]["outcome"]=="C")]
        if choices:
            picks.extend(max(choices,key=lambda pair:(any(r["steps"]>=10 for r in pair),
                                 any(r["outcome"]=="N" for r in pair))))
        else:
            ordered=sorted(group,key=lambda r:r["steps"])
            assert len(ordered)>=2
            picks.extend([ordered[0],ordered[-1]])
    assert len(picks)==18 and any(r["steps"]>=10 for r in picks) and any(r["outcome"]!="C" for r in picks)
    return picks


def select_review(pool,rng):
    by={g:[r for r in pool if r["group"]==g] for g in COUNTS}
    manuals={}
    for g,n in (("BCP",4),("SAGE",3),("DSW",3)):
        options=[p for p in combinations(by[g],n) if len({r["qid"] for r in p})==n
                 and any(r["outcome"]=="C" for r in p) and any(r["outcome"]!="C" for r in p)]
        rng.shuffle(options)
        manuals[g]=max(options,key=lambda p:(sum(r["steps"]>=10 for r in p),sum(r["outcome"]!="C" for r in p)))
    manual={r["trajectory_id"] for entries in manuals.values() for r in entries}
    rr=[r for r in pool if r["trajectory_id"] in manual]
    assert len(rr)==10 and sum(r["steps"]>=10 for r in rr)>=5 and sum(r["outcome"]!="C" for r in rr)>=5
    stability=set()
    for g in COUNTS:
        threshold=8 if g=="SAGE" else 10
        selected=list(manuals[g])
        rest=[r for r in by[g] if r not in selected]
        rng.shuffle(rest)
        while len(selected)<6:
            covers={(r["steps"]>=threshold,r["outcome"]=="C") for r in selected}
            extra=max(rest,key=lambda r:((r["steps"]>=threshold,r["outcome"]=="C") not in covers,
                                         all(r["qid"]!=s["qid"] for s in selected)))
            selected.append(extra)
            rest.remove(extra)
        assert {r["steps"]>=threshold for r in selected}=={False,True}
        assert {r["outcome"]=="C" for r in selected}=={False,True}
        stability.update(r["trajectory_id"] for r in selected)
    return manual,stability


def clear_assertions(roster,sets):
    assert Counter(r["group"] for r in roster)==COUNTS
    assert len({r["trajectory_id"] for r in roster})==len(roster)==60
    assert all(r["steps"]>0 and r["question_sha256"] not in excluded_hashes(r["group"],sets) for r in roster)
    for g,n in (("BCP",1),("SAGE",1),("DSW",2)):
        rows=[r for r in roster if r["group"]==g]
        assert set(Counter(r["qid"] for r in rows).values())=={n}
        assert set(Counter(r["question_sha256"] for r in rows).values())=={n}
        ids={i for r in rows for i in r["source_ids"]}
        if g=="BCP":
            assert ids<=sets["train"] and not ids&(sets["test"]|sets["dev_bcp"])
        elif g=="SAGE":
            assert not ids&(sets["sage_ids"]|sets["dev_sage"])
        else:
            assert not ids&(sets["dsw_ids"]|sets["dev_dsw"])
    assert Counter(r["group"] for r in roster if r["stability"])=={"BCP":6,"SAGE":6,"DSW":6}
    assert Counter(r["group"] for r in roster if r["manual"])=={"BCP":4,"SAGE":3,"DSW":3}
    assert all(r["stability"] for r in roster if r["manual"])


def prepare(root,dev,sage_dev):
    rng=random.Random(SEED)
    sets=exclusion_sets(dev,sage_dev)
    gold={g:read(NATURAL/"EVALUATION_ONLY"/f"{name}.json") for g,name in NAMES.items()}
    gold["DSW"]={str(row["id"]):row for row in read(DSW/"dedup-183955/PILOT_PRIVATE.json")}
    pool,shortages=[],{}
    for g,source in SOURCES.items():
        paths=sorted(p for p in source.iterdir() if "__rep" in p.name)
        assert len(paths)=={"BCP":1600,"SAGE":569,"DSW":128}[g]
        rng.shuffle(paths)
        if g=="DSW":
            pool.extend(dsw_pick(paths,gold[g],sets))
        else:
            selected,shortages[g]=stratified(g,paths,gold[g],grade_natural(g),sets)
            pool.extend(selected)
    manual,stability=select_review(pool,rng)
    inputs={g:{} for g in COUNTS}
    answers={g:{} for g in COUNTS}
    roster=[]
    for r in pool:
        g,tid=r["group"],r["trajectory_id"]
        inputs[g][tid]=r["archive"]
        answers[g][tid]=r["gold"]
        roster.append({k:v for k,v in r.items() if k not in ("archive","gold")}|
                      dict(manual=tid in manual,stability=tid in stability))
    clear_assertions(roster,sets)
    manifests={"INPUTS.internal.json":inputs,"GOLD.internal.json":answers}
    for name,data in manifests.items():
        save(root/name,data)
    save(root/"BLIND_COHORT_MANIFEST.json",dict(seed=SEED,roster=roster,counts=COUNTS,
         exclusion_counts=dict(development=50,development_bcp_distinct=len(sets["dev_bcp"]),bcp_test=166,
                               sage_test=sets["sage_rows"],dsw_test=377),
         exclusion_sha256={name:digest(path) for name,path in dict(development=dev,bcp_split=BCP_SPLIT,
                            sage_test=SAGE_TEST,dsw_test=DSW_TEST,sage_dev=sage_dev).items()},
         overlap=dict(development=0,bcp_test=0,sage_test=0,dsw_test=0),
         source_id_methods=dict(sage_native_columns=sets["sage_native_id_columns"],
              sage_fallback="Canonical parquet filename and row index where source_id is absent"),
         dsw_natural_test_directory_opened=False,shortages=shortages,
         sealed_sha256={name:digest(root/name) for name in manifests}))
    verify_seal(root)


def verify_seal(root):
    manifest=read(root/"BLIND_COHORT_MANIFEST.json")
    assert manifest["counts"]==COUNTS and manifest["seed"]==SEED
    assert manifest["overlap"]==dict(development=0,bcp_test=0,sage_test=0,dsw_test=0)
    assert not manifest["dsw_natural_test_directory_opened"]
    assert all(digest(root/name)==sig for name,sig in manifest["sealed_sha256"].items())
    assert len(manifest["roster"])==60
    return manifest


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("dev",type=Path)
    p.add_argument("sage_dev",type=Path)
    a=p.parse_args()
    prepare(a.root,a.dev,a.sage_dev)
