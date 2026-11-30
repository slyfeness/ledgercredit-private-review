"""Verify provenance, one-retry contract and synchronized v2 delivery files."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from logic import advance

FILES=("CONDITIONS.jsonl","CALL_LABELS.jsonl","ROUND_LABELS.jsonl","ENTITY_MATCH.jsonl","DERIVED.jsonl","RAW_JUDGE.jsonl","RUN_LOG.md")
EXPECTED={"170__rep1":(7,8),"528__rep1":(10,11),"970__rep1":(11,12),"20__rep1":(17,18)}
ROOT=Path(sys.argv[1])
MANIFEST=Path(sys.argv[2])
PRIVATE=re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{24,}|sk-[A-Za-z0-9_-]{24,}|hf_[A-Za-z0-9]{24,})")
digests={row.split()[1]:row.split()[0] for row in MANIFEST.read_text(encoding="ascii").splitlines()}
assert set(digests)==set(FILES)=={p.name for p in ROOT.iterdir()}
for name in FILES:
    data=(ROOT/name).read_bytes()
    assert digests[name]==sha256(data).hexdigest()
    assert not PRIVATE.search(data), "credential-pattern hit"

def read(name):
    return [json.loads(line) for line in (ROOT/name).read_bytes().splitlines()]

conditions=read("CONDITIONS.jsonl")
calls=read("CALL_LABELS.jsonl")
rounds=read("ROUND_LABELS.jsonl")
entity=read("ENTITY_MATCH.jsonl")
derived=read("DERIVED.jsonl")
raw=read("RAW_JUDGE.jsonl")
for group in (conditions,derived):
    assert Counter(r["trajectory_id"] for r in group)==Counter({k:1 for k in EXPECTED})
assert len(calls)==45 and len(rounds)==49
for tid,(nc,nr) in EXPECTED.items():
    cc=[r for r in calls if r["trajectory_id"]==tid]
    rr=[r for r in rounds if r["trajectory_id"]==tid]
    assert [r["call_idx"] for r in cc]==list(range(1,nc+1)) and len(rr)==nr
    assert all(isinstance(r["query"],str) for r in cc)
    state={"main_candidate":None,"closed_conditions":[]}
    for r in rr:
        assert "raw_delta" in r
        if r["status"]=="ok":
            state=advance(state,r["delta"])
        assert state==r["state"]

pairs=defaultdict(list)
metrics=defaultdict(Counter)
base_keys={"conditions":{"question"},"calls":{"conditions","call_idx","thought_before_call","search_query",
           "returned_snippets","following_thought","earlier_queries"},
           "rounds":{"conditions","previous_state","thought"},"entity":{"main_candidate","submitted_answer"}}
for row in raw:
    tid,stage,attempt=row["trajectory_id"],row["stage"],row["attempt"]
    assert tid in EXPECTED and stage in base_keys
    request=row["request"]
    assert request["model"]=="gpt-oss-120b" and request["temperature"]==0
    assert len(request["messages"])==2 and set(request)=={"model","temperature","max_tokens","response_format","messages"}
    data=json.loads(request["messages"][1]["content"])
    assert set(data)==base_keys[stage]|({"validation_failure"} if attempt==2 else set())
    pairs[(tid,stage,row["key"])].append((attempt,data,row["validation_error"]))
    c=metrics[stage]
    c["requests"]+=1
    c["first_failed"]+=attempt==1 and row["validation_error"] is not None
    c["retries"]+=attempt==2
    c["retry_failed"]+=attempt==2 and row["validation_error"] is not None
    c["json_failed"]+=row["validation_error"]=="judge_invalid_json"

for (_,stage,_), attempts in pairs.items():
    assert [n for n,_,_ in attempts] in ([1],[1,2])
    if len(attempts)==2:
        assert stage=="calls"
        _,first,err=attempts[0]
        _,second,_=attempts[1]
        assert err and second=={**first,"validation_failure":err}
for row in calls:
    key=(row["trajectory_id"],"calls",row["call_idx"])
    if row["status"]=="skipped_conditions":
        assert key not in pairs
    else:
        a=pairs[key]
        assert row["validation"]=={"first_error":a[0][2],"final_error":a[-1][2]}
        assert row["retried"]==(len(a)==2)
log=(ROOT/"RUN_LOG.md").read_text(encoding="utf-8")
received={}
for stage in base_keys:
    m=re.search(r"^\|"+stage+r"\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|",log,re.M)
    assert m
    want=tuple(metrics[stage][k] for k in ("requests","first_failed","retries","retry_failed","json_failed"))
    assert tuple(map(int,m.groups()))==want
    received[stage]=dict(metrics[stage])
print(json.dumps({"counts":received,"rows":dict(conditions=len(conditions),calls=len(calls),rounds=len(rounds),
      entity=len(entity),derived=len(derived),raw=len(raw)),
      "usable":dict(conditions=sum(r["status"]=="ok" for r in conditions),
      calls=sum(r["status"]=="ok" for r in calls), rounds=sum(r["status"]=="ok" for r in rounds),
      entity=sum(r["status"]=="ok" for r in entity))}))

