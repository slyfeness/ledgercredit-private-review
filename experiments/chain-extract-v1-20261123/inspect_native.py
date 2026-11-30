import json,sys
from pathlib import Path
from collections import Counter
base=Path(sys.argv[1])/"trajectories"
for q in sys.argv[2:]:
    root=base/(q+"__rep1")
    d=json.loads((root/"trajectory.json").read_bytes())
    report=json.loads((root/"TERMINAL.json").read_bytes())
    rounds=d["rounds"]
    tool=d["tool_events"]
    info={"id":q, "terminal":report["status"],"top_keys":list(d),"round_keys":list(rounds[0]),
          "rounds":len(rounds),"tools":len(tool),"last_content_len":len(rounds[-1].get("content") or ""),
          "maximum_thought_chars":max(len(r.get("reasoning_content") or "") for r in rounds),
          "tool_counts_by_round":dict(Counter(e["round_id"] for e in tool))}
    if tool:
        e=tool[0]
        nxt=next((r for r in rounds if r["round_id"]==e["round_id"]+1),{})
        messages=nxt.get("actor_visible_messages",[])
        info.update(tool_keys=list(e),next_roles=dict(Counter(m["role"] for m in messages)),
                    exact_result_type=type(e.get("exact_result")).__name__,next_exact_return=next(
                    ({k:v for k,v in m.items() if k!="content"} for m in messages if m.get("content")==e.get("exact_result")),None),
                    result_msg_fields=[list(m) for m in messages if m["role"] in ("tool","function")][:5])
    print(json.dumps(info))
