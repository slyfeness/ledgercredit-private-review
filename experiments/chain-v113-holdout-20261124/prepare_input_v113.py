"""Prepare the verified holdout inputs without reading sealed references."""
from pathlib import Path
from hashlib import sha256
import json, sys

ROOT=Path.cwd()
V7=Path(r"C:/Users/24413/.codex/chain-extract-v7-20261124")
V81=Path(r"C:/Users/24413/.codex/chain-reader-v81-20261124")
V8=Path(r"C:/Users/24413/.codex/chain-reader-v8-20261124")
IDS=("270","299","319","301","405","183","233","342")
CONDITIONS="9bf6ac67b43daf71a6456db1ca88aea536eb2648882aeef2aec4aea748f98c1a"
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
sys.path[:0]=[str(V7/"code"),str(V81/"code"),str(V8/"code")]
from chain_extractor import prepare, replace_text, encode
from chain_extractor_v3 import numbered, prepare_numbered
from mechanisms_v81 import belief_point


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line]


split_p=V81/"split.json"
assert digest(split_p)==SPLIT
split=read(split_p)
train,test=(set(map(str,split[k])) for k in ("train","test"))
assert (len(train),len(test))==(664,166) and not train&test and set(IDS)<=train
conditions_path=ROOT/"CONDITIONS_holdout.json"
assert digest(conditions_path)==CONDITIONS
conditions=read(conditions_path)
assert set(conditions)-{"note"}==set(IDS)
selection=read(V7/"SELECTION.json")
assert selection["split_sha256"]==SPLIT
manifest=read(V7/"RESULT_HASHES.json")
strict=read(ROOT/"STRICT.json")
grading=read(ROOT/"grading_v113.internal.json")
config=read(V7/"code/config_v7.json")
out=ROOT/"input"; (out/"prepared").mkdir(parents=True,exist_ok=True)
files, metadata, belief = {}, {}, []
for q in IDS:
    tid=q+"__rep1"
    fixed=selection["traces"][q]
    trajectory=ROOT/"originals"/(q+".trajectory.json")
    terminal=read(ROOT/"originals"/(q+".TERMINAL.json"))
    assert digest(trajectory)==terminal["trajectory"]["sha256"]==fixed["trace_sha256"]
    assert terminal["run_id"]==tid and str(terminal["query_id"])==q
    data=prepare(read(trajectory),terminal,config["thought_truncation"])
    assert sha256(data["question"].encode()).hexdigest()==terminal["question_sha256"]
    _,steps,_,_,ending=prepare_numbered(data,"S")
    assert len(steps)==fixed["steps"] and strict[q]==fixed["strict"]
    folder=Path("S")/tid/"R1"
    state,raw=(V7/"results"/folder/name for name in ("STATE.jsonl","RAW.jsonl"))
    for p in (state,raw):
        assert digest(p)==manifest[p.relative_to(V7/"results").as_posix()]
    states={r["stage"]:r["state"] for r in rows(state) if r["type"]!="final"}
    decisions={r["stage"]:r["parsed"] for r in rows(raw) if r["phase"]=="B" and not r["error"]}
    assert set(decisions)==set(range(1,len(steps)+1))
    def current(stage):
        return next((v["name"] for v in states[stage]["candidates"] if v["status"]=="当前"),None)
    def excluded(stage):
        return [v["name"] for v in states[stage]["candidates"] if v["status"]=="已排除"]
    reference=grading[q]
    assert reference["timeline"]==[{"stage":stage,"candidate":current(stage)} for stage in sorted(states)]
    names=list(dict.fromkeys(x["candidate"] for x in reference["timeline"] if x["candidate"] is not None))
    verdicts={n:dec["exact"] or dec["alias"] for n,dec in zip(names,reference["diagnostic"],strict=True)}
    belief_result=belief_point(reference["timeline"],verdicts)
    belief.append({"query_id":q,"trajectory_id":tid,"run":"R1",**belief_result})
    metadata[q]={"question":data["question"],"question_sha256":terminal["question_sha256"],
                 "gold":reference["gold"][0],"t_belief":belief_result["t_belief"]}
    final=None if ending["formal_answer"]=="未交卷" else ending["formal_answer"]
    step_rows=[]
    for s in steps:
        t=s["step"]
        old,new=set(),set()
        for call in s["calls"]:
            for doc in call["returned"]:
                (new if "sentences" in doc else old).add(doc["docid"])
        decision=decisions[t]
        step_rows.append({"step":t,"queries":[c["query"] for c in s["calls"]],
                          "returns":[{k:v for k,v in c.items() if k!="query"} for c in s["calls"]],
                          "document_sentences":s["document_sentences"],"before":s["before"],"after":s["after"],
                          "after_marker":s["marker"],"new_docs":len(new),"old_docs":len(old-new),
                          "candidate_before":current(t-1),"candidate_after":current(t),
                          "excluded_before":excluded(t-1),"excluded_after":excluded(t),
                          "v7_B":{"main_candidate":decision["main_candidate"],"excluded":decision["excluded"]},
                          "strict":strict[q][str(t)],"final_sentences":numbered(final,"F") if final and t==len(steps) else []})
    value={"query_id":q,"trajectory_id":tid,"group":fixed["group"],"termination":ending["termination_code"],
           "termination_reason":ending["termination_reason"],"formal_answer":final,"conditions_sha256":CONDITIONS,
           "conditions":conditions[q],"steps":step_rows,"initial_candidate":current(0)}
    p=out/"prepared"/(tid+".json")
    replace_text(p,encode(value)+"\n")
    files[tid]={"trajectory_sha256":digest(trajectory),"prepared_sha256":digest(p),"steps":len(step_rows),
                "v7_R1_raw_sha256":digest(raw),"v7_R1_state_sha256":digest(state),"group":fixed["group"],
                "strict_steps":sum(bool(x["strict"]) for x in step_rows)}
run_manifest={"frozen_split_sha256":SPLIT,"conditions_sha256":CONDITIONS,
              "train":len(train),"test":len(test),"source":files,"stages":sum(f["steps"] for f in files.values())}
assert run_manifest["stages"]==69
replace_text(out/"INPUT_MANIFEST.json",encode(run_manifest)+"\n")
replace_text(out/"METADATA.json",encode(metadata)+"\n")
replace_text(out/"BELIEF.internal.jsonl","".join(encode(r)+"\n" for r in belief))
print({"training_cases":len(files),"stages":69,"belief_found":sum(r["t_belief"] is not None for r in belief),
       "belief_method":"offline R1 candidates compared with gold; v8.1 belief_point"})
