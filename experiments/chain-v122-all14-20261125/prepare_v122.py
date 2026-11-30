from pathlib import Path
import json
from shutil import copyfile
from v122_inputs import OLD,HOLD,IDS,HASHES,read,digest,check_split,load_cases

root=Path.cwd()
v81=Path(r"C:/Users/24413/.codex/chain-reader-v81-20261124")
v10=Path(r"C:/Users/24413/.codex/chain-state-v10-20261124")
v113=Path(r"C:/Users/24413/.codex/chain-v113-holdout-20261124")
old_metadata=read(Path(r"C:/Users/24413/.codex/chain-v11-20261124/input/METADATA.json"))
old_gold_file=v81/"grading_all.internal.json"
hold_gold_file=v113/"grading_v113.internal.json"
out=root/"input"
(out/"prepared").mkdir(parents=True,exist_ok=True)
train=check_split(v81/"split.json")
old_gold=read(old_gold_file)
assert set(old_gold["gold"])<=train
assert old_gold["gold_sha256"]=="c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"
hold_gold=read(hold_gold_file)
assert set(hold_gold)==set(HOLD)
for name,src in {
    "split.json":v81/"split.json","CONDITIONS_v10.json":v10/"CONDITIONS_v10.json",
    "CONDITIONS_holdout.json":v113/"CONDITIONS_holdout.json","ANSWER_TYPES_all14.json":root/"ANSWER_TYPES_all14.json",
    "MANIFEST_v10.json":v10/"INPUT_MANIFEST.json","MANIFEST_holdout.json":v113/"input/INPUT_MANIFEST.json",
}.items():
    if name in HASHES: assert digest(src)==HASHES[name]
    copyfile(src,out/name)
types=read(out/"ANSWER_TYPES_all14.json")
prior_types=read(Path(r"C:/Users/24413/.codex/chain-v114-v121-holdout-20261125/ANSWER_TYPES_holdout.json"))
assert all(types[q]==prior_types[q] for q in HOLD)
old_belief={str(t["query_id"]):t["t_belief"] for line in (v81/"BELIEF.jsonl").read_bytes().splitlines()
            if (t:=json.loads(line))["run"]=="R1" and str(t["query_id"]) in OLD}
hold_belief={t["query_id"]:t["t_belief"] for line in (v113/"input/BELIEF.internal.jsonl").read_bytes().splitlines()
             if (t:=json.loads(line))["run"]=="R1" and t["query_id"] in HOLD}
assert set(old_belief)==set(OLD) and set(hold_belief)==set(HOLD)
m={}
for ids,gold,meta,belief,prepared in (
    (OLD,old_gold["gold"],old_metadata,old_belief,v10/"prepared"),
    (HOLD,{q:hold_gold[q]["gold"] for q in HOLD},read(v113/"input/METADATA.json"),hold_belief,v113/"input/prepared")):
    for q in ids:
        assert len(gold[q])==1 and isinstance(gold[q][0],str)
        assert meta[q]["gold"]==gold[q][0] and meta[q]["t_belief"]==belief[q]
        m[q]={**meta[q],"gold":gold[q][0],"t_belief":belief[q]}
        name=q+"__rep1.json"
        copyfile(prepared/name,out/"prepared"/name)
(out/"METADATA.json").write_text(json.dumps(m,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8",newline="\n")
cases,_=load_cases(out)
print("14 training cases, 154 steps (85 old and 69 holdout), original prepared hashes and configured gold/belief sources verified")
