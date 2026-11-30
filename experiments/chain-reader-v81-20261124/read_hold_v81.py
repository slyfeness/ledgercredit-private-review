"""Display selected original turns for reference labeling. Do not import gold or v7 state."""
from pathlib import Path
import json
import sys

from run_v81 import HOLD, freeze_gate, load, put_json


def read_original(root,q):
    assert q in HOLD
    freeze_gate(root/"split.json")
    trajectory=load(root/"originals"/(q+".trajectory.json"))
    rounds={r["round_id"]:r for r in trajectory["rounds"]}
    events={}
    for event in trajectory["tool_events"]:
        events.setdefault(event["round_id"],[]).append(event)
    steps=[]
    for step,rid in enumerate(sorted(events),1):
        after=rounds.get(rid+1,{})
        calls=[]
        for event in events[rid]:
            args=event["exact_arguments"]
            if isinstance(args,str):
                args=json.loads(args)
            calls.append({"event":event["event_id"],"query":args["query"],
                          "docs":event["retrieved_documents"]})
        steps.append({"stage":step,"round":rid,"calls":calls,
                      "thinking_after":after.get("reasoning_content"),"content_after":after.get("content")})
    return {"query_id":q,"terminal":trajectory["metadata"]["terminal_status"],
            "at_first":rounds[1].get("reasoning_content"),"steps":steps}


if __name__=="__main__":
    root=Path.cwd()
    for q in sys.argv[1:]:
        result=read_original(root,q)
        put_json(root/"original_views"/(q+".json"),result)
        def short(text,n=480):
            return (text or "")[-n:].replace("\n"," ")
        print(q,result["terminal"],len(result["steps"]))
        print(0,short(result["at_first"]))
        for item in result["steps"]:
            print(item["stage"]," ; ".join(r["query"] for r in item["calls"]),short(item["thinking_after"]))
