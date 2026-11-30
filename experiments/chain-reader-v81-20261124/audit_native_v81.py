"""Cross-check Qwen request parameters against per-request native vLLM captures."""
from collections import Counter
import json
from pathlib import Path
import sys

root=Path(sys.argv[1])
def lines(path):
    return [json.loads(x) for x in path.read_bytes().splitlines() if x]
params={(p["query_id"],p["step"]):p["sampling"] for p in lines(root/"REQUESTS.jsonl") if p["status"]=="待调用"}
captured={}
for path in sorted(root.glob("actor-*/SAMPLING_PARAMS_ACTUAL/*.json")):
    assert path.stem not in captured
    captured[path.stem]=path
checks=Counter()
for row in lines(root/"RAW.jsonl"):
    if row.get("http_status")!=200:
        checks["http_not_200"]+=1
        continue
    raw=json.loads(row["raw"])
    key=raw["id"].removeprefix("chatcmpl-")
    sample=json.loads(captured.pop(key).read_bytes())
    actual=sample["sampling_params_actual"]["attributes"]
    mismatch=[field for field,value in params[row["query_id"],row["step"]].items() if actual[field]!=value]
    assert not mismatch,(row["query_id"],row["step"],row["sample"],mismatch)
    checks["native_sampling_receipt_matches"]+=1
    checks["prompt_token_hash_matches"]+=bool(row["prompt_tokens_verified"])
result={**checks,"unmatched_native_captures":len(captured)}
(root/"NATIVE_AUDIT.json").write_text(json.dumps(result)+"\n",encoding="ascii")
print(json.dumps(result))
