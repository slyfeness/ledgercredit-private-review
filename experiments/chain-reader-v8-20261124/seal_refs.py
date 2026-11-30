"""Validate and seal hand-written v8 reference labels before reader requests."""
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,"code")
from chain_extractor import encode,jsonl,replace_text
from mechanisms_v8 import derive_run
from chain_reader_v8 import validate_reader


def load(path):
    return json.loads(path.read_bytes())


def hashfile(p):
    return sha256(p.read_bytes()).hexdigest()


def main(root):
    receipt=load(root/"A1_RECEIPT.json")
    assert all(hashfile(root/name)==sha for name,sha in receipt["files"].items())
    folder=root/"REF"
    folder.mkdir(exist_ok=True)
    assert not (folder/"SEAL.json").exists(),"reference already sealed"
    hashes={}
    trajectories=[]
    for path in sorted((root/"ref-decisions").glob("*.json")):
        q=path.stem
        hand=load(path)
        tid=q+"__rep1"
        chain=load(root/"COMPACT"/tid/"R1.json")
        n=len(chain["stages"])
        assert len(hand["a"])==n
        t=hand["t"]
        assert t is None or 1<=t<=n
        goal_counts={r["stage"]:len(r["subgoals"]) for r in chain["stages"]}
        labels=[]
        for s,codes in enumerate(hand["a"],1):
            assert goal_counts[s]==len(codes),(q,s)
            ref=[]
            for i,word in enumerate(codes,1):
                same,needed,prior,result,quality=word.split()
                prev_j,prev_i=map(int,same.split(".")) if same!="-" else (None,None)
                ref.append({"index":i,"same_as":{"step":prev_j,"subgoal":prev_i} if prev_j is not None else None,
                            "needed":{"y":"需要","n":"不需要"}[needed],
                            "answered_before":int(prior) if prior!="-" else None,
                            "result":{"f":"找到","n":"否定","x":"没结果"}[result],
                            "quality":{"A":"准确","G":"太泛","O":"对象错","L":"漏了查询里的对象"}[quality],
                            "reason":"参考判断依据本步紧凑行与此前链。"})
            temporary={"subgoals":ref,"answerable":False,"answer":None,"basis_steps":[],"answer_reason":hand["why"]}
            assert validate_reader(temporary,s,goal_counts),(q,s)
            labels.append({"stage":s,"result":temporary})
        derived=derive_run(chain,labels,{t:True} if t is not None else {})
        result={"query_id":q,"trajectory_id":tid,"chain":"R1","reference_t_star":t,
                "t_star_basis":hand["why"],"steps":derived["steps"],
                "source":"Codex reference",
                "source_reading":"按原轨迹思考和查询对齐 R1，返回核对与子目标及充分点有关的片段。"}
        p=folder/(tid+".json")
        replace_text(p,encode(result)+"\n")
        hashes[p.relative_to(root).as_posix()]=hashfile(p)
        trajectories.append(q)
    assert set(trajectories)=={"170","528","688","266","231","55","694","1247"}
    seq={"sealed_utc":datetime.now(timezone.utc).isoformat(),
         "trajectories":trajectories,"hashes":hashes,"a1_hashes":receipt["files"]}
    replace_text(folder/"SEAL.json",encode(seq)+"\n")
    print({"tracks":len(trajectories),"files":len(hashes),"sealed_utc":seq["sealed_utc"]})


if __name__=="__main__":
    main(Path.cwd())
