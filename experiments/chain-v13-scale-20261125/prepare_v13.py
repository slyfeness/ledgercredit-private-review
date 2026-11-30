"""Freeze thirty extra training trajectories from the exact v7 outcome index."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from chain_extractor import prepare
from chain_extractor_v3 import prepare_numbered, numbered
from prepare_v7 import strict_steps

SPLIT = "f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
USED = {"18","55","87","170","205","231","257","266","323","528","688","694","853","1078","1190","1247",
        "270","299","319","301","405","183","233","342"}
TRAJECTORIES = Path("/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO4_REGEN_20261122")
SOURCE = TRAJECTORIES / "natural_search/BrowseCompPlus/trajectories"
INDEX = TRAJECTORIES / "BROWSECOMP_100_TRAJECTORY_REVIEW/REVIEW_INDEX_PRIVATE.json"


def read(path):
    return json.loads(path.read_bytes())


def save(path,data):
    part=path.with_suffix(path.suffix+".part")
    part.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    part.replace(path)


def select(work, split_path, config_path):
    raw=split_path.read_bytes()
    assert sha256(raw).hexdigest()==SPLIT
    split=json.loads(raw)
    train,test=(set(map(str,split[x])) for x in ("train","test"))
    assert (len(train),len(test))==(664,166) and not train&test and USED<=train
    pool=read(INDEX)
    if isinstance(pool,dict):
        pool=next((pool[k] for k in ("rows","trajectories","cases") if k in pool),list(pool.values()))
    index={str(r["id"]).removesuffix("__rep1"):r for r in pool}
    assert len(index)==100 and Counter(r["outcome"] for r in index.values())=={"C":27,"W":12,"N":61}
    assert set(index)=={p.name.removesuffix("__rep1") for p in SOURCE.glob("*__rep1")}
    assert USED<=set(index)
    config=read(config_path)
    chosen, skipped, data_hashes, questions=[], [], {}, {}
    prepared=work/"prepared_new"
    prepared.mkdir()
    for group in ("W","C","N"):
        quota={"W":8,"C":10,"N":30-len(chosen)}[group]
        accepted=0
        for q in sorted((q for q,r in index.items() if r["outcome"]==group),key=int):
            item={"query_id":q,"group":group}
            if q in test:
                skipped.append({**item,"reason":"test_split"})
                continue
            assert q in train
            if q in USED:
                skipped.append({**item,"reason":"already_used_v81_or_holdout"})
                continue
            if accepted>=quota:
                skipped.append({**item,"reason":"quota_filled"})
                continue
            tid=q+"__rep1"
            source=SOURCE/tid
            terminal=read(source/"TERMINAL.json")
            trace_bytes=(source/"trajectory.json").read_bytes()
            sh=sha256(trace_bytes).hexdigest()
            assert sh==index[q]["source_sha256"]==terminal["trajectory"]["sha256"]
            assert terminal["run_id"]==tid and str(terminal["query_id"])==q
            trace=json.loads(trace_bytes)
            count=len(trace["tool_events"])
            if count<3:
                skipped.append({**item,"reason":"fewer_than_3_tool_calls","tool_calls":count})
                continue
            data=prepare(trace,terminal,config["thought_truncation"])
            assert sha256(data["question"].encode()).hexdigest()==terminal["question_sha256"]
            _,steps,_,_,ending=prepare_numbered(data,"S")
            strict=strict_steps(trace,steps)
            final=None if ending["formal_answer"]=="未交卷" else ending["formal_answer"]
            cooked=[]
            for s in steps:
                t=s["step"]
                old,new=set(),set()
                for call in s["calls"]:
                    for doc in call["returned"]:
                        (new if "sentences" in doc else old).add(doc["docid"])
                cooked.append({"step":t,"queries":[c["query"] for c in s["calls"]],
                    "returns":[{k:v for k,v in c.items() if k!="query"} for c in s["calls"]],
                    "document_sentences":s["document_sentences"],"before":s["before"],"after":s["after"],
                    "after_marker":s["marker"],"new_docs":len(new),"old_docs":len(old-new),"strict":strict[str(t)],
                    "final_sentences":numbered(final,"F") if final and t==len(steps) else []})
            output={"query_id":q,"trajectory_id":tid,"group":group,"termination":ending["termination_code"],
                    "termination_reason":ending["termination_reason"],"formal_answer":final,"steps":cooked}
            save(prepared/(tid+".json"),output)
            data_hashes[q]={"trajectory_sha256":sh,"prepared_sha256":sha256((prepared/(tid+".json")).read_bytes()).hexdigest()}
            questions[q]={"question":data["question"],"question_sha256":terminal["question_sha256"],"t_belief":None}
            chosen.append({**item,"steps":len(steps),"tool_calls":count,"trajectory_id":tid})
            accepted+=1
    assert len(chosen)==30 and len(skipped)==70
    counts=Counter(r["group"] for r in chosen)
    save(work/"SELECTION_v13.json",{"split_sha256":SPLIT,"counts":counts,"selected":chosen,"skipped":skipped})
    save(work/"PREPARED_NEW.json",data_hashes)
    save(work/"QUESTIONS_NEW.json",questions)
    print(json.dumps({"selection":len(chosen),"groups":counts,"stages":sum(r["steps"] for r in chosen),
                      "skipped":Counter(r["reason"] for r in skipped)}),flush=True)


if __name__=="__main__":
    select(*(Path(p) for p in sys.argv[1:]))
