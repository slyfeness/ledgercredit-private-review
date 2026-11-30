"""Re-shard raw receipts below the direct API batch ceiling without editing any records."""
from hashlib import sha256
from pathlib import Path

from execute_state_v10 import atomic,compact,digest,load

p=Path("RAW_INDEX.json")
origin=Path("RAW_INDEX_SLURM.json")
if not origin.exists():
    origin.write_bytes(p.read_bytes())
old=load(origin)
by={}
for row in old["files"]:
    path=Path(row["path"])
    assert digest(path)==row["sha256"]
    by.setdefault((row["trajectory"],row["run"]),[]).append(path)
records=[]
for (trajectory,run),paths in by.items():
    payload=b"".join(p_.read_bytes() for p_ in paths)
    run_parts=[]
    out=[]
    size=0
    for line in payload.splitlines(keepends=True):
        if out and size+len(line)>170_000:
            run_parts.append(b"".join(out))
            out=[]
            size=0
        out.append(line)
        size+=len(line)
    if out: run_parts.append(b"".join(out))
    assert b"".join(run_parts)==payload
    for i,part in enumerate(run_parts,1):
        f=Path("RAW")/trajectory/f"{run}-delivery-{i:03}.jsonl"
        f.write_bytes(part)
        records.append({"path":f.as_posix(),"sha256":sha256(part).hexdigest(),"bytes":len(part),
                        "rows":len(part.splitlines()),"trajectory":trajectory,"run":run})
assert sum(x["rows"] for x in records)==old["requests"]
atomic(p,compact({"requests":old["requests"],"files":records,"slurm_index_sha256":digest(origin)})+"\n")
print({"requests":old["requests"],"transport_parts":len(records),"bytes":sum(x["bytes"] for x in records)})
