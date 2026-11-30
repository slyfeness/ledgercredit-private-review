from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from run_v2 import load_inputs, run_chain

cases,receipt,s,prompts,digest=load_inputs(Path("INPUT_CHECKED.json"),Path("sealed"))
c=cases[0]
for group in "RMO":
    requests=[]
    def mock(port, body):
        payload=json.loads(body["messages"][1]["content"])
        requests.append(payload)
        n=len(requests)
        if n==1:
            return 200,json.dumps({"choices":[{"message":{"content":"{", "reasoning_content":"synthetic"}}]})
        if n==4:
            return 500, "{}"
        value={"intent":"stub","reaction_quote":"","new_info":"stub","reaction":"stub"}
        return 200,json.dumps({"choices":[{"message":{"content":json.dumps(value), "reasoning":"synthetic"}}],
                               "usage":{"completion_tokens":3}})
    with TemporaryDirectory() as temp:
        out=Path(temp)/group
        result=run_chain(group,c,s[c["trajectory_id"]],prompts,out,1,mock)
        assert len(requests)==9 and requests[0]==requests[1]
        assert all("formal_answer" not in p["current"] for p in requests[:-2])
        assert requests[-1]["ledger"][0]["intent"]==(s[c["trajectory_id"]][0]["intent"] if group=="O" else "stub")
        assert requests[2]["ledger_before"][0]["intent"]==requests[-1]["ledger"][0]["intent"]
        assert sum(a["attempt"]==2 for a in result["attempts"])==1
        assert result["attempts"][3]["parse_error"]=="http_500"
        assert all(a["reasoning_present"] for k,a in enumerate(result["attempts"]) if k!=3)
print("3 synthetic chains passed, including JSON-only retry, HTTP nonretry and S-prefix/B isolation")
