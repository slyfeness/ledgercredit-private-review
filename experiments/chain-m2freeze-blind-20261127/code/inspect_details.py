from pathlib import Path
from collections import Counter
import json
import sys
from pyarrow.parquet import ParquetFile

base=Path("/file_storage01/home/weiyu/lanyi")
nat=base/"projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124"
dsw=base/"projects/deepsearch-world-pilot"
result={}
def read(p):
    return json.loads(p.read_bytes())
def keys(value):
    return list(value) if isinstance(value,dict) else type(value).__name__

for g,pool,ename in (("BCP","natural_search/BrowseCompPlus","BrowseCompPlus"),
                     ("SAGE","natural_sage_sci/SAGE","SAGE"),
                     ("DSW",None,None)):
    folder=(nat/pool if pool else dsw/"pilot-184534")/"trajectories"
    p=next(p for p in sorted(folder.iterdir()) if "__rep" in p.name)
    t=read(p/"trajectory.json")
    terms=read(p/"TERMINAL.json")
    task=t["metadata"]
    event=t["tool_events"][0]
    first=t["rounds"][0]
    r=dict(metadata=keys(task),task_detail=keys(task.get("task")),first_round=keys(first),
           tool_event=keys(event),tool_return=keys(event.get("observation")),
           terminal=keys(terms),terminal_status=terms.get("status"),model=task["model"])
    if event.get("observation"):
        v=event["observation"]
        r["observation_payload"]=keys(v.get("results",[None])[0] if isinstance(v,dict) and v.get("results") else None)
    if ename:
        gold=read(nat/"EVALUATION_ONLY"/f"{ename}.json")
        gld=gold[p.name.split("__rep")[0]]
        r["source_locator"]=gld["source_locator"]
        ep=nat/"EVALUATION_ONLY"/ename
        files=list(ep.glob("PREGRADES*.json"))
        docs=read(files[0])
        r["pregrade_root"]=keys(docs)[:9] if isinstance(docs,dict) else type(docs).__name__
        if isinstance(docs,dict):
            r["pregrade_nested"]={n:(keys(x[0]) if isinstance(x,list) and x else keys(x))
              for n,x in list(docs.items())[:2]}
        states=Counter()
        for x in ep.glob("MANUAL_DECISIONS*.jsonl"):
            states.update(json.loads(line)["state"] for line in x.read_bytes().splitlines() if line)
        r["grade_states"]=states
    result[g]=r
sage=base/"projects/新实验/data/long_pilot/sage/10turn_2to5_steps_gemini-2.5-flash_e5_top3_10turn_best_of_2_to_7_300_samples_each_test.parquet"
q=ParquetFile(sage)
result["sage_test"]={"rows":q.metadata.num_rows,"data_source_types":str(q.schema_arrow.field("data_source").type),
                     "data_source_unique":len(set(q.read(columns=["data_source"]).column(0).to_pylist()))}
test=base/"datasets/long-horizon-benchmarks-20261111/deepsearch-world/test_v1.jsonl"
row=json.loads(test.open("rb").readline())
result["dsw_test"]={"prompt_type":type(row["prompt"]).__name__,"prompt_len":len(row["prompt"]),
                    "prompt_keys":keys(row["prompt"][0]) if isinstance(row["prompt"],list) else None,
                    "id_type":type(row["id"]).__name__}
Path(sys.argv[1]).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
