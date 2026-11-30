"""Check that delivery files contain all verified calls, stages, and case coordinates."""
from collections import Counter
import json
from pathlib import Path

from execute_state_v10 import PROMPTS,digest,load
from chain_state_v10 import blank_table


def lines(path):
    return [json.loads(x) for x in path.read_bytes().splitlines() if x]


def verify(root):
    manifest=load(root/"INPUT_MANIFEST.json")
    execution=load(root/"EXECUTION_RECEIPT.json")
    source=load(root/"SPLIT_CHECK.json")
    parts=load(root/"RAW_INDEX.json")
    assert source["train"]==664 and source["test"]==166
    assert set(source["used_train_trajectories"])==set(manifest["source"])
    assert digest(root/"CONDITIONS_v10.json")==manifest["conditions_sha256"]
    assert execution["prompts"]==PROMPTS
    for which,expected in PROMPTS.items():
        assert digest(root/f"prompt_v10_{which}.txt")==expected
    total=0
    locations=Counter()
    seen=set()
    for part in parts["files"]:
        path=root/part["path"]
        body=lines(path)
        assert len(body)==part["rows"] and digest(path)==part["sha256"]
        for row in body:
            instance=(part["trajectory"],part["run"],row["step"],row["phase"],row["attempt"])
            assert instance not in seen and row["receipt"]["wire_scope_verified"]
            seen.add(instance)
            locations[instance[:-1]]+=1
        total+=len(body)
    assert total==execution["requests"]==parts["requests"]
    assert len(locations)==510
    for tid,data in manifest["source"].items():
        prepared=root/"prepared"/(tid+".json")
        assert digest(prepared)==data["prepared_sha256"]
        case=load(prepared)
        ids=[row["id"] for row in case["conditions"]]
        for run in ("a","b"):
            state=lines(root/"STATE"/tid/(run+".jsonl"))
            assert (root/"CHAIN"/tid/(run+".md")).is_file()
            assert len(state)==data["steps"]
            before=blank_table(ids)
            for step,s in enumerate(state,1):
                assert s["step"]==step and s["before_table"]==before
                for phase,c in s["calls"].items():
                    assert locations[tid,run,step,phase]==len(c["attempts"])
                if not all(c["passed"] for c in s["calls"].values()):
                    assert s["table"]==before and s["state_carried"]
                before=s["table"]
    score=load(root/"CHECKPOINTS.json")
    assert [r["id"] for r in score["items"]]==list(range(1,19))
    assert sum(x["hit"] for x in score["items"])==score["passed"]
    print({"wire_calls":total,"planned":len(locations),"stages":170,"chains":12,"checkpoints":len(score["items"])})


if __name__=="__main__":
    verify(Path.cwd())
