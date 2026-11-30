from pathlib import Path
import json
from hashlib import sha256
from collections import Counter
def j(p): return json.loads(p.read_bytes())
def jl(p): return [json.loads(x) for x in p.read_bytes().splitlines()]
def user(r): return json.loads(r["request"]["messages"][1]["content"])
root=Path.cwd()
ref=j(root/"REF/SEAL.json")
for name,h in {**ref["a1_hashes"],**ref["hashes"]}.items():
    assert sha256((root/name).read_bytes()).hexdigest()==h
for name,h in j(Path(r"C:/Users/24413/.codex/chain-extract-v7-20261124")/"RESULT_HASHES.json").items():
    assert sha256((Path(r"C:/Users/24413/.codex/chain-extract-v7-20261124")/"results"/name).read_bytes()).hexdigest()==h
counts=Counter()
for q in ref["trajectories"]:
    tid=q+"__rep1"
    chain={}
    for run in ("R1","R2"):
        chain[run]=j(root/"COMPACT"/tid/f"{run}.json")
        a1=jl(root/"SUBGOALS"/tid/f"{run}.jsonl")
        for r in a1:
            for a in r["attempts"]:
                assert user(a)["state"].keys()=={"candidates"}
                counts["a1"]+=1
    replies={}
    for var,run in (("R1a","R1"),("R1b","R1"),("R2a","R2")):
        replies[var]=jl(root/"READER"/tid/f"{var}.jsonl")
        c=chain[run]
        text=[c["start_line"],*(s["line"] for s in c["stages"])]
        for r in replies[var]:
            t=r["stage"]
            for a in r["attempts"]:
                p=user(a)
                assert set(p)=={"题目","所问对象类型","此前链","本步"}
                assert p["本步"]==text[t] and p["此前链"]==text[:t]
                counts["reader"]+=1
    assert [r["attempts"][0]["request"] for r in replies["R1a"]]==[r["attempts"][0]["request"] for r in replies["R1b"]]
for row in jl(root/"MEMORY.jsonl"):
    for a in row["attempts"]:
        assert set(user(a))=={"题目","所问对象类型"}
        counts["memory"]+=1
assert counts=={"a1":232,"reader":349,"memory":16}
print(json.dumps({"reference_hashes":len(ref["hashes"]),"v7_files_unchanged":407,**counts},ensure_ascii=False))
