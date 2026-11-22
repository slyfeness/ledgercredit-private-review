"""Recheck archival integrity, scope, and published evidence links."""
from collections import Counter
from pathlib import Path
import gzip
import hashlib
import json
import re

root=Path(__file__).resolve().parent
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def rows(name):
    return [json.loads(s) for s in (root/name).read_text(encoding="utf-8-sig").splitlines() if s]

assert sha((root/"RULES_V3.1_FROZEN.md").read_bytes())=="cb9fd37bb419f4ab28a8a348e704d1e5595e309535b7aec1992385c8d8d641d1"
coverage=rows("SAMPLE_COVERAGE.jsonl")
by_key={(r["dataset"],r["question_id"],r["stage_id"]):r for r in coverage}
assert len(coverage)==len(by_key)==17
assert sum(r["status"]=="COMPLETE_RAW" for r in coverage)==10
assert sum(len(r["verified_rollouts"]) for r in coverage)==48
assert sum(r["original_present"] for r in coverage)==15
for r in rows("INPUT_PROTOCOL_VERIFICATION.jsonl"):
    assert r["prefix_ids_matched"] is True and r["native_guide_ids_match"] is True
    assert all(r["initial_messages_old_and_new_equal"]) and all(r["actual_prompt_sha"])
for row in rows("RAW_EVIDENCE_INDEX.jsonl"):
    blob=(root/row["path"]).read_bytes()
    assert sha(blob)==row["compressed_sha256"] and len(blob)==row["compressed_bytes"]
    original=gzip.decompress(blob)
    assert sha(original)==row["sha256"] and len(original)==row["bytes"]
assert len({k for k in (root/"OLD_REVISIONS").glob("*.md")})==4
numbers=Counter()
claims=set()
for row in rows("MECHANISM_COUNTS.jsonl"):
    k=(row["dataset"],row["question_id"],row["stage_id"])
    case=by_key[k]
    assert case["status"]=="COMPLETE_RAW"
    assert set(row["replicates"])<=set(case["verified_rollouts"])
    for branch in row["replicates"]:
        token=(row["mechanism"],k,branch)
        assert token not in claims
        claims.add(token)
    numbers[row["mechanism"],row["guide_type"],"stage"]+=1
    numbers[row["mechanism"],row["guide_type"],"rollout"]+=len(row["replicates"])
assert numbers["M1","NEUTRAL","stage"]==1 and numbers["M1","NEUTRAL","rollout"]==1
assert [numbers["M2","NEUTRAL",n] for n in ("stage","rollout")]==[8,23]
assert [numbers["M2","UNCLEAR",n] for n in ("stage","rollout")]==[1,1]
assert [numbers["M3","NEUTRAL",n] for n in ("stage","rollout")]==[4,12]
for path in root.rglob("*.md"):
    for ref in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf-8-sig")):
        if "://" in ref or ref.startswith("#"):
            continue
        target=(path.parent/ref.split("#",1)[0]).resolve()
        assert target.is_relative_to(root) and target.exists(), (path,ref)
manifest=root/"SHA256SUMS.txt"
if manifest.is_file():
    for line in manifest.read_text(encoding="utf-8").splitlines():
        s,file=line.split("  ",1)
        assert sha((root/file).read_bytes())==s,file
print("Verified 17 selected stages, 10 full pairs, 48 sealed rollouts, 4 old overlays and all links.")

