from pathlib import Path
import shutil
import sys
import json
from hashlib import sha256
from v11_runner import IDS, HASHES, read, digest, frozen_inputs, prepare_returns, atomic, dump

cwd=Path.cwd()
origin=Path(r"C:/Users/24413/.codex/chain-state-v10-20261124")
v8=Path(r"C:/Users/24413/.codex/chain-reader-v8-20261124")
v81=Path(r"C:/Users/24413/.codex/chain-reader-v81-20261124")
inputs=cwd/"input"
inputs.mkdir(exist_ok=True)
split=read(v81/"split.json")
train,test=(set(map(str,split[k])) for k in ("train","test"))
assert digest(v81/"split.json")==HASHES["split.json"]
assert (len(train),len(test))==(664,166) and not train&test and set(IDS)<=train
shutil.copyfile(v81/"split.json",inputs/"split.json")
for name in ("CONDITIONS_v10.json","INPUT_MANIFEST.json"):
    shutil.copyfile(origin/name,inputs/name)
(inputs/"prepared").mkdir(exist_ok=True)
belief={}
for line in (v81/"BELIEF.jsonl").read_bytes().splitlines():
    item=json.loads(line)
    if item["run"]=="R1" and str(item["query_id"]) in IDS:
        q=str(item["query_id"])
        assert q not in belief
        belief[q]=item["t_belief"]
assert set(belief)==set(IDS)
sys.path.insert(0,str(v8))
import grade_v8
grade_v8.IDS=IDS
gold=grade_v8.selected_gold(Path(r"C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/V31_REVIEW20_COMPLETE/work_bcp/GOLD.json"))
manifest=read(origin/"INPUT_MANIFEST.json")
metadata={}
for q in IDS:
    tid=q+"__rep1"
    sources=v8 if q in ("170","55") else v81
    path=sources/"originals"/(q+".trajectory.json")
    terminal=read(sources/"originals"/(q+".TERMINAL.json"))
    assert digest(path)==terminal["trajectory"]["sha256"]==manifest["source"][tid]["trajectory_sha256"]
    first=min(read(path)["rounds"], key=lambda row:row["round_id"])
    question=next(m["content"] for m in first["actor_visible_messages"] if m["role"]=="user")
    assert sha256(question.encode()).hexdigest()==terminal["question_sha256"]
    fixed=origin/"prepared"/(tid+".json")
    assert digest(fixed)==manifest["source"][tid]["prepared_sha256"]
    shutil.copyfile(fixed,inputs/"prepared"/fixed.name)
    metadata[q]={"question":question,"question_sha256":terminal["question_sha256"],
                 "t_belief":belief[q], "gold":gold[q][0]}
atomic(inputs/"METADATA.json", dump(metadata)+"\n")
cases,_,prompts=frozen_inputs(cwd,inputs)
for case in cases:
    rows,_=prepare_returns(case["steps"])
    for step in case["steps"]:
        decoded={k:[v["docid"],v["text"]] for k,v in rows[step["step"]]["citations"].items()}
        assert decoded==step["document_sentences"], (case["trajectory_id"],step["step"],len(decoded),len(step["document_sentences"]))
print("Training 6/6; 85 steps; 6 prepared SHA-256 checked; 6 question SHA-256 checked")
print("Primary reference counts by ID", [len(gold[q]) for q in IDS])
