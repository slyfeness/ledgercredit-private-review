import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys

from chain_extractor import conditions, encode, load, prepare, replace_text

ORIGINAL=("170","528","301","853","55","429","1055","689")
FALLBACK={"689":("183","635")}
SPLIT="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"

def select(source,split_path,work,cfg):
    split=split_path.read_bytes()
    view=json.loads(split)
    train,test=(set(map(str,view[k])) for k in ("train","test"))
    assert sha256(split).hexdigest()==SPLIT and len(test)==166 and not train&test
    ids=[]
    changes=[]
    for q in ORIGINAL:
        assert q in train or q in test
        chosen=next(x for x in (q,*FALLBACK.get(q,())) if x in train and x not in ids)
        if q!=chosen:
            changes.append({"original":q,"selected":chosen,"type":"中途超长思考"})
        ids.append(chosen)
    meta={"original_ids":ORIGINAL,"selected_ids":ids,"substitutions":changes,"split_sha256":SPLIT,"traces":{}}
    for q in ids:
        folder=source/"trajectories"/(q+"__rep1")
        trace=(folder/"trajectory.json").read_bytes()
        terminal=load(folder/"TERMINAL.json")
        assert terminal["run_id"]==q+"__rep1" and sha256(trace).hexdigest()==terminal["trajectory"]["sha256"]
        data=prepare(json.loads(trace),terminal,cfg["thought_truncation"])
        out=work/q
        out.mkdir()
        replace_text(out/"PREPARED.json",encode(data)+"\n")
        meta["traces"][q]={"sha256":terminal["trajectory"]["sha256"],"terminal":terminal["status"],
                           "rings":len(data["rings"]),"calls":sum(len(r.get("calls",[])) for r in data["rings"]),
                           "not_fed":sum(not c["fed_to_model"] for r in data["rings"] for c in r.get("calls",[])),
                           "truncated_thoughts":sum(any(len(a)>8000 for a in p["thought"]) for p in data["quote_sources"]),
                           "input_audit":data["input_audit"],"artifact_sha256":sha256((out/"PREPARED.json").read_bytes()).hexdigest()}
    replace_text(work/"SELECTION.json",encode(meta)+"\n")
    print(json.dumps({"traces":[[q,m["rings"],m["not_fed"],len(m["input_audit"])] for q,m in meta["traces"].items()]}),flush=True)

def condition_run(work,cfg,url):
    selected=load(work/"SELECTION.json")["selected_ids"]
    jobs=[]
    cfg={**cfg,**cfg["condition_run"],"url":url}
    prompt=Path(__file__).with_name("conditions.txt").read_text(encoding="utf-8")
    def run(q):
        out=work/q
        data=load(out/"PREPARED.json")
        result,error,attempts=conditions(data["question"],prompt,cfg,out/"condition_checkpoint")
        replace_text(out/"CONDITIONS.json",encode(result)+"\n")
        replace_text(out/"CONDITION_RECEIPT.json",encode({"error":error,"attempts":attempts})+"\n")
        print(json.dumps({"query_id":q,"phase":"conditions","error":error,"requests":len(attempts)}),flush=True)
        return error
    with ThreadPoolExecutor(max_workers=8) as pool:
        jobs=list(pool.map(run,selected))
    if any(jobs):
        raise SystemExit("condition requests failed")
    sha={q:sha256((work/q/"CONDITIONS.json").read_bytes()).hexdigest() for q in selected}
    replace_text(work/"CONDITION_HASHES.json",encode(sha)+"\n")

if __name__=="__main__":
    cmd,*args=sys.argv[1:]
    cfg=load(Path(__file__).with_name("config.json"))
    if cmd=="prepare":
        select(*(Path(x) for x in args),cfg)
    else:
        condition_run(Path(args[0]),cfg,args[1])