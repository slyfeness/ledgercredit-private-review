"""Verify five artifact hashes and the observation window of the archived requests."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT=Path(sys.argv[1]); manifest=Path(sys.argv[2])
FILES={"FACTS.jsonl","LEDGER_A.jsonl","FINAL_B.json","RAW_JUDGE.jsonl","RUN_LOG.md"}
digests={line.split()[1]:line.split()[0] for line in manifest.read_text(encoding="ascii").splitlines()}
assert set(digests)==FILES=={p.name for p in ROOT.iterdir()}
secret=re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{24,}|sk-[A-Za-z0-9_-]{24,}|hf_[A-Za-z0-9]{24,})")
for name,expected in digests.items():
    raw=(ROOT/name).read_bytes()
    assert sha256(raw).hexdigest()==expected and not secret.search(raw)

def rows(name):
    return [json.loads(line) for line in (ROOT/name).read_bytes().splitlines()]

facts=rows("FACTS.jsonl")
ledger=rows("LEDGER_A.jsonl")
requests=rows("RAW_JUDGE.jsonl")
assert [f["stage"] for f in facts]==list(range(1,8))
assert [r["stage"] for r in ledger]==list(range(1,8))
assert [r["first_supported"] for r in facts]==[[],[],[],[],["k1","k2"],[],[]]
assert all(len(f["returned"])==5 and all(len(x["body_first_800"])<=800 for x in f["returned"]) for f in facts)
b=json.loads((ROOT/"FINAL_B.json").read_bytes())
groups=defaultdict(list)
for r in requests:
    body=r["request"]
    assert (body["model"],body["temperature"],body["reasoning_effort"])==("gpt-oss-120b",0,"high")
    data=json.loads(body["messages"][1]["content"])
    assert set(data) in ({"question","assertions","current","ledger_before"},{"question","assertions","ledger","formal_answer"})
    if r["phase"]=="A":
        stage=r["stage"]
        assert len(data["ledger_before"])==stage-1 and data["current"]["stage"]==stage
        assert ("formal_answer" in data["current"])==(stage==7)
    else:
        assert r["phase"]=="B" and r["stage"] is None
        assert len(data["ledger"])==7
        for original,brow in zip(facts,data["ledger"],strict=True):
            assert set(brow)==set(original)|{"intent","new_info","reaction","reaction_quote"}
            assert all(brow[k]==v for k,v in original.items())
    groups[(r["phase"],r["stage"])].append(r)

assert list(groups)==[("A",i) for i in range(1,8)]+[("B",None)]
for batch in groups.values():
    assert [r["attempt"] for r in batch] in ([1],[1,2])
    if len(batch)==2:
        assert batch[0]["parse_error"]=="json_parse_failed" and batch[0]["request"]==batch[1]["request"]
print(json.dumps({"requests":len(requests),"parse_failures":sum(r["parse_error"]=="json_parse_failed" for r in requests),
                  "retries":sum(r["attempt"]==2 for r in requests),"transport_failures":sum(
                    r["parse_error"] is not None and r["parse_error"]!="json_parse_failed" for r in requests),
                  "final_outputs_missing":sum(a[-1]["parse_error"] is not None for a in groups.values()),
                  "reasoning_full_present":sum(bool(r["reasoning_full"]) for r in requests),
                  "exact_quotes":sum(r["reaction_quote_check"]["exact_match"] is True for r in ledger),
                  "quote_present":sum(r["reaction_quote_check"]["quote_present"] for r in ledger)}))

