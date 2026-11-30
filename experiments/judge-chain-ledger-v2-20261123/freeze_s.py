from datetime import datetime, timezone
from pathlib import Path
from hashlib import sha256
import json

base=Path("stage_s")
recorded=datetime.now(timezone.utc).isoformat(timespec="seconds")
manual=json.loads(Path("manual_s.json").read_bytes())
for case in json.loads(Path("INPUT_CHECKED.json").read_bytes()):
    tid=case["trajectory_id"]
    folder=base/tid
    folder.mkdir()
    paths=case["steps"]
    labels, full=manual[tid]
    assert len(paths)==len(labels)==len(full["stages"])
    for entry, step in zip(labels, paths):
        assert entry["stage"]==step["facts"]["stage"]
        q=entry["reaction_quote"]
        assert not q or (q in step["next_thinking"] and len(q.split())<=20), (tid, entry["stage"])
        assert all(n<entry["stage"] for n in entry["same_as"])
        entry["recorded_at_utc"]=recorded
    full["recorded_at_utc"]=recorded
    for name,rows in (("FACTS.jsonl",[step["facts"] for step in paths]),("S_A.jsonl",labels),("S_B.json",[full])):
        with (folder/name).open("x",encoding="utf-8",newline="\n") as f:
            for item in rows:
                f.write(json.dumps(item,ensure_ascii=False)+"\n")
pinned={p.relative_to(base).as_posix():sha256(p.read_bytes()).hexdigest() for p in sorted(base.rglob("*")) if p.is_file()}
Path("S_HASHES.json").write_text(json.dumps(pinned),encoding="ascii")
print(json.dumps({"files":len(pinned),"recorded_at":recorded}))
