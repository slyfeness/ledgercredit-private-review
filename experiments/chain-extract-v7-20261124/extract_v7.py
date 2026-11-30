"""Run sealed-reference v7 annotation on the existing resident allocation."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import monotonic

from chain_extractor import encode, load, replace_text
from chain_extractor_v7 import run_case
from prepare_v7 import configuration

FILES=("CHAIN.md","STATE.jsonl","CITES.jsonl","CLAIMS.jsonl","RAW.jsonl")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line]


def gate(work):
    seal=load(work/"REF/SEAL.json")
    selection=load(work/"SELECTION.json")
    source=load(work/"CONDITION_STAGE.json")
    assert seal["repository"]=="slyfeness/ledgercredit-private-review" and seal["branch"]=="review/chain-extract-v7-20261124"
    assert seal["files"]==len(seal["hashes"])==20
    assert len(seal["commit"])==40 and all(c in "0123456789abcdef" for c in seal["commit"])
    assert seal["selection_sha256"]==source["selection_sha256"]==digest(work/"SELECTION.json")
    assert seal["conditions_sha256"]==source["conditions_sha256"]==digest(work/"CONDITIONS.jsonl")
    assert set(seal["hashes"])=={f"REF/{q}__rep1/{f}" for q in selection["references"]
                               for f in ("REF_STATE.jsonl","REF_CHAIN.md")}
    assert all(digest(work/name)==sha for name,sha in seal["hashes"].items())
    assert datetime.fromisoformat(seal["committed_utc"].replace("Z","+00:00"))<=datetime.now(timezone.utc)
    return seal,selection


def main(work,service_path):
    t=monotonic()
    seal,selection=gate(work)
    service,config,prompts=configuration(service_path)
    urls=service["endpoints"]
    assert len(urls)==4
    conditions={row["query_id"]:row for row in rows(work/"CONDITIONS.jsonl")}
    qids=list(selection["traces"])
    assert len(conditions)==len(qids)==40 and set(conditions)==set(qids)
    data={}
    for q in qids:
        path=work/"prepared"/f"{q}.json"
        assert digest(path)==selection["traces"][q]["prepared_sha256"]
        data[q]=load(path)
    jobs=[(q,run) for q in qids for run in ("R1","R2")]
    print(encode({"phase":"extraction_start","runs":len(jobs),"reference_seal":seal["commit"]}),flush=True)
    out=work/"runs"
    out.mkdir()
    begin=datetime.now(timezone.utc).isoformat()
    def one(pair):
        i,(q,run)=pair
        folder=out/f"{q}__rep1"/run
        def progress(phase,step,attempts,error):
            print(encode({"query_id":q,"run":run,"phase":phase,"step":step,"attempts":attempts,"error":error}),flush=True)
        result=run_case(data[q],conditions[q],prompts,{**config,"url":urls[i%4]},folder,progress)
        assert len(rows(folder/"STATE.jsonl"))==selection["traces"][q]["steps"]+2
        stats={key:value for key,value in result.items() if key!="raw"}
        stats["requests"]=len(result["raw"])
        stats["invalid_fact_condition_ids"]=sum(len(r.get("invalid_conditions",[])) for r in rows(folder/"CITES.jsonl"))
        print(encode({"chain_complete":q,"run":run,"calls":stats["requests"]}),flush=True)
        return {"query_id":q,"run":run,"replica":i%4,**stats}
    with ThreadPoolExecutor(max_workers=80) as pool:
        stats=list(pool.map(one,enumerate(jobs)))
    result={"step_id":f"{os.environ['SLURM_JOB_ID']}.{os.environ['SLURM_STEP_ID']}",
            "started_utc":begin,"elapsed_seconds":monotonic()-t,"runs":stats,"reference_seal":seal["commit"]}
    replace_text(work/"EXTRACTION_STAGE.json",encode(result)+"\n")
    print(encode({"extraction_complete":len(stats),"requests":sum(r["requests"] for r in stats),
                  "elapsed_seconds":result["elapsed_seconds"]}),flush=True)


if __name__=="__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
