"""Shape only the six frozen training trajectories into v10 inference inputs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

IDS=("170","205","853","18","55","1190")
SPLIT_SHA="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
EXPECTED_CONDITIONS="9d3273f4c2e09f34b087395fdc0bdda3541c9183aecd609146782a8286fd096d"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line]


def freeze_inputs(root,v7,v8,v81):
    split_path=v81/"split.json"
    assert digest(split_path)==SPLIT_SHA
    split=read(split_path)
    training,testing=({str(q) for q in split[key]} for key in ("train","test"))
    assert (len(training),len(testing))==(664,166) and not training&testing
    assert set(IDS)<=training
    condition_path=root/"CONDITIONS_v10.json"
    assert digest(condition_path)==EXPECTED_CONDITIONS
    conditions=read(condition_path)
    assert set(conditions)-{"note"}==set(IDS)
    selection=read(v7/"SELECTION.json")
    assert selection["split_sha256"]==SPLIT_SHA
    freeze=read(v7/"RESULT_HASHES.json")
    sys.path.insert(0,str(v7/"code"))
    from chain_extractor import prepare, replace_text,encode
    from chain_extractor_v3 import numbered,prepare_numbered
    cfg=read(v7/"code/config_v7.json")
    output=root/"prepared"
    output.mkdir(exist_ok=True)
    run_rows={}
    for q in IDS:
        tid=q+"__rep1"
        fixed=selection["traces"][q]
        origins=v8 if q in ("170","55") else v81
        p=origins/"originals"/(q+".trajectory.json")
        terminal=read(origins/"originals"/(q+".TERMINAL.json"))
        assert digest(p)==terminal["trajectory"]["sha256"]==fixed["trace_sha256"]
        data=prepare(read(p),terminal,cfg["thought_truncation"])
        assert sha256(data["question"].encode()).hexdigest()==terminal["question_sha256"]
        _,steps,_,_,ending=prepare_numbered(data,"S")
        assert len(steps)==fixed["steps"]
        folder=Path("S")/tid/"R1"
        state_path,raw_path=[v7/"results"/folder/name for name in ("STATE.jsonl","RAW.jsonl")]
        for path in (state_path,raw_path):
            assert digest(path)==freeze[path.relative_to(v7/"results").as_posix()]
        states={s["stage"]:s["state"] for s in rows(state_path) if s["type"]!="final"}
        decisions={r["stage"]:r["parsed"] for r in rows(raw_path) if r["phase"]=="B" and not r["error"]}
        assert set(decisions)==set(range(1,len(steps)+1))
        def current(stage):
            return next((v["name"] for v in states[stage]["candidates"] if v["status"]=="当前"),None)
        def excluded(stage):
            return [v["name"] for v in states[stage]["candidates"] if v["status"]=="已排除"]
        answer=None if ending["formal_answer"]=="未交卷" else ending["formal_answer"]
        prepared=[]
        for s in steps:
            t=s["step"]
            past,new=set(),set()
            for call in s["calls"]:
                for doc in call["returned"]:
                    (new if "sentences" in doc else past).add(doc["docid"])
            raw=decisions[t]
            prepared.append({"step":t, "queries":[c["query"] for c in s["calls"]],
                             "returns":[{k:v for k,v in c.items() if k!="query"} for c in s["calls"]],
                             "document_sentences":s["document_sentences"],"before":s["before"],"after":s["after"],
                             "after_marker":s["marker"],"new_docs":len(new),"old_docs":len(past-new),
                             "candidate_before":current(t-1),"candidate_after":current(t),
                             "excluded_before":excluded(t-1),"excluded_after":excluded(t),
                             "v7_B":{"main_candidate":raw["main_candidate"],"excluded":raw["excluded"]},
                             "strict":fixed["strict"][str(t)],
                             "final_sentences":numbered(answer,"F") if answer and t==len(steps) else []})
        value={"query_id":q,"trajectory_id":tid,"group":fixed["group"],"termination":ending["termination_code"],
               "termination_reason":ending["termination_reason"],"formal_answer":answer,"conditions_sha256":EXPECTED_CONDITIONS,
               "conditions":conditions[q],"steps":prepared,"initial_candidate":current(0)}
        destination=output/(tid+".json")
        replace_text(destination,encode(value)+"\n")
        run_rows[tid]={"trajectory_sha256":digest(p),"prepared_sha256":digest(destination),"steps":len(prepared),
                       "v7_R1_raw_sha256":digest(raw_path),"v7_R1_state_sha256":digest(state_path),
                       "group":fixed["group"],"strict_steps":sum(bool(s["strict"]) for s in prepared)}
    manifest={"frozen_split_sha256":SPLIT_SHA,"conditions_sha256":EXPECTED_CONDITIONS,"train":len(training),
              "test":len(testing),"source":run_rows,"stages":sum(x["steps"] for x in run_rows.values())}
    replace_text(root/"INPUT_MANIFEST.json",encode(manifest)+"\n")
    print(encode(manifest))


if __name__=="__main__":
    freeze_inputs(Path.cwd(),*(Path(x) for x in sys.argv[1:]))
