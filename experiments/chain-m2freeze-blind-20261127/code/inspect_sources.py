from pathlib import Path
import json
import sys

BASE=Path("/file_storage01/home/weiyu/lanyi")
NATURAL=BASE/"projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124"
DSW=BASE/"projects/deepsearch-world-pilot"
output={}


def shape(x):
    if isinstance(x,dict):
        return {"dict":len(x),"keys":list(x)[:14],"first_type":type(next(iter(x.values()),None)).__name__}
    if isinstance(x,list):
        return {"list":len(x),"first":shape(x[0]) if x else None}
    return type(x).__name__


sources={"BCP":NATURAL/"natural_search/BrowseCompPlus/trajectories",
         "SAGE":NATURAL/"natural_sage_sci/SAGE/trajectories","DSW":DSW/"pilot-184534/trajectories"}
for tag,root in sources.items():
    children=sorted(p for p in root.iterdir() if "__rep" in p.name)
    chosen=next(p for p in children if p.is_dir())
    files=[p for p in sorted(chosen.iterdir()) if p.is_file()]
    output[tag]={"count":len(children),"sample":chosen.name,"is_symlink":chosen.is_symlink(),
                 "files":{p.name:p.stat().st_size for p in files}}
    for name in ("summary.json","receipt.json","trajectory.json","rollout.json","FINAL.json"):
        path=chosen/name
        if path.is_file():
            data=json.loads(path.read_bytes())
            output[tag][name]=shape(data)
            if isinstance(data,dict):
                output[tag][name]["children"]={k:shape(v) for k,v in data.items()}
for tag,name in (("BCP","BrowseCompPlus"),("SAGE","SAGE")):
    evalroot=NATURAL/"EVALUATION_ONLY"
    raw=json.loads((evalroot/f"{name}.json").read_bytes())
    child=next(iter(raw.values())) if isinstance(raw,dict) else raw[0]
    output[tag]["gold"]=shape(raw)|{"item":shape(child)}
    output[tag]["eval_files"]=[p.name for p in sorted((evalroot/name).iterdir()) if p.is_file()]
    for p in sorted((evalroot/name).glob("*.jsonl")):
        with p.open("rb") as f:
            first=f.readline()
        if first:
            output[tag][p.name]=shape(json.loads(first))
for k,p in (("gold",DSW/"dedup-183955/PILOT_PRIVATE.json"),
            ("verdict",next((DSW/"pilot-184534/verdicts").glob("*.json")))):
    raw=json.loads(p.read_bytes())
    output["DSW"][k]=shape(raw)
    if isinstance(raw,dict):
        output["DSW"][k]["children"]={x:shape(y) for x,y in list(raw.items())[:12]}
from pyarrow.parquet import ParquetFile
sage=BASE/"projects/新实验/data/long_pilot/sage/10turn_2to5_steps_gemini-2.5-flash_e5_top3_10turn_best_of_2_to_7_300_samples_each_test.parquet"
output["SAGE"]["exclusion_columns"]=ParquetFile(sage).schema_arrow.names
test=BASE/"datasets/long-horizon-benchmarks-20261111/deepsearch-world/test_v1.jsonl"
with test.open("rb") as f:
    output["DSW"]["exclusion_columns"]=list(json.loads(f.readline()))
Path(sys.argv[1]).write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf8")
