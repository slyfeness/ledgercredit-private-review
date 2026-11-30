"""Verify the private transfer without printing any source or annotated text."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT=Path(sys.argv[1])
DIGESTS=Path(sys.argv[2])
EXPECTED={"1138__rep1":(9,10),"528__rep1":(10,11),"970__rep1":(11,12),"20__rep1":(17,18)}
FILES=("CONDITIONS.jsonl","CALL_LABELS.jsonl","ROUND_LABELS.jsonl","DERIVED.jsonl","RUN_LOG.md")
PATTERN=re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{24,}|sk-[A-Za-z0-9_-]{24,})")

manifest={row.split()[1]:row.split()[0] for row in DIGESTS.read_text(encoding="ascii").splitlines()}
assert set(manifest)==set(FILES)=={p.name for p in ROOT.iterdir()}
for name in FILES:
    data=(ROOT/name).read_bytes()
    assert manifest[name]==sha256(data).hexdigest()
    assert not PATTERN.search(data)

def rows(name):
    return [json.loads(x) for x in (ROOT/name).read_bytes().splitlines()]

cs=rows("CONDITIONS.jsonl")
calls=rows("CALL_LABELS.jsonl")
rounds=rows("ROUND_LABELS.jsonl")
derived=rows("DERIVED.jsonl")
for xs in (cs,derived):
    assert Counter(r["trajectory_id"] for r in xs)==Counter({tid:1 for tid in EXPECTED})
seen={r["trajectory_id"]:{c["id"] for c in r["conditions"]} for r in cs}
for tid,(expected_calls,expected_rounds) in EXPECTED.items():
    q=[r for r in calls if r["trajectory_id"]==tid]
    rr=[r for r in rounds if r["trajectory_id"]==tid]
    assert [r["call_idx"] for r in q]==list(range(1,expected_calls+1))
    assert len(rr)==expected_rounds
    assert sorted({r["round_id"] for r in rr})==[r["round_id"] for r in rr]
    assert all(isinstance(r["query"],str) for r in q)
    assert all(r["target"]==["none"] or set(r["target"])<=seen[tid] for r in q if r["status"]=="ok")
    assert all(set(r["closed_conditions"])<=seen[tid] for r in rr if r["status"]=="ok")
    d=next(r for r in derived if r["trajectory_id"]==tid)
    assert set(d["strict_repeat_I_N_call_indices"])<=set(range(1,expected_calls+1))
    if d["condition_status"]=="ok":
        assert set(d["repeated_call_indices"])<=set(range(1,expected_calls+1))
    assert d["annotation_complete"]==(bool(seen[tid]) and all(x["status"]=="ok" for x in q+rr))
assert len(calls)==sum(c for c,_ in EXPECTED.values()) and len(rounds)==sum(r for _,r in EXPECTED.values())
log=(ROOT/"RUN_LOG.md").read_text(encoding="utf-8")
m=re.search(r"总请求 (\d+)，失败 (\d+)，其中 JSON 解析失败 (\d+)",log)
assert m
planned=cs+calls+rounds
assert tuple(map(int,m.groups()))==(sum(x["status"]!="skipped_conditions" for x in planned),
                                   sum(x["status"]=="judge_failed" or bool(x.get("initial_validation_error")) for x in planned),
                                   sum(x["error"]=="judge_invalid_json" for x in planned))
print(json.dumps({"conditions":len(cs),"calls":len(calls),"rounds":len(rounds),"derived":len(derived),
                  "requests":int(m[1]),"failed":int(m[2]),"json_failed":int(m[3]),
                  "complete_trajectories":sum(r["annotation_complete"] for r in derived)}))

