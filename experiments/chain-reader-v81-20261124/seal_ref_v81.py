"""Freeze manually reviewed holdout annotations before any holdout reader call."""
from datetime import datetime, timezone
from pathlib import Path

from run_v81 import HOLD, digest, load, put_json
from mechanisms_v81 import classify, validate_reader


def main(root):
    receipt=load(root/"A1_RECEIPT.json")
    assert all(digest(root/name)==value for name,value in receipt["hashes"].items())
    folder=root/"REF"
    assert not (folder/"SEAL.json").exists(), "The holdout reference is already sealed"
    hashes={}
    for q in HOLD:
        tid=q+"__rep1"
        hand=load(root/"ref-decisions"/(q+".json"))
        chain=load(root/"COMPACT"/tid/"R1.json")
        stages=chain["stages"]
        limits={s["stage"]:len(s["subgoals"] or []) for s in stages}
        assert len(hand["steps"])==len(stages)
        assert hand["belief_basis"] and hand["evidence_basis"]
        belief,evidence=hand["t_belief"],hand["t_evidence"]
        assert belief is None or 0<=belief<=len(stages)
        assert evidence is None or 1<=evidence<=len(stages)
        output=[]
        for source, reviewed in zip(stages,hand["steps"],strict=True):
            stage=source["stage"]
            assert reviewed["stage"]==stage
            goals=reviewed["subgoals"]
            row={"subgoals":goals,"established":False,"answer":None,"basis_steps":[],
                 "established_reason":hand["evidence_basis"]}
            assert validate_reader(row,stage,limits)
            assert all(g["quality"] in ("准确","太泛","对象错","漏了查询里的对象") for g in goals)
            output.append({"stage":stage,"category":classify(source,goals,evidence),"subgoals":goals})
        path=folder/(tid+".json")
        put_json(path,{"query_id":q,"trajectory_id":tid,"chain":"R1","t_belief":belief,"t_evidence":evidence,
                       "belief_basis":hand["belief_basis"],"evidence_basis":hand["evidence_basis"],
                       "steps":output,"source":"Codex reference"})
        hashes[path.relative_to(root).as_posix()]=digest(path)
    seal={"sealed_utc":datetime.now(timezone.utc).isoformat(),"ids":list(HOLD),
          "hashes":hashes,"a1_hashes":receipt["hashes"]}
    put_json(folder/"SEAL.json",seal)
    print({"sealed":len(hashes),"utc":seal["sealed_utc"]})


if __name__=="__main__":
    main(Path.cwd())
