"""Package the complete probe receipts as individually verified JSONL shards."""
from hashlib import sha256
from pathlib import Path

from run_v81 import load, put_json


def split(root, name, max_bytes):
    payload=(root/name).read_bytes()
    paths=[]
    part=[]
    size=0
    for line in payload.splitlines(keepends=True):
        if part and size+len(line)>max_bytes:
            paths.append(b"".join(part))
            part,size=[],0
        part.append(line)
        size+=len(line)
    if part:
        paths.append(b"".join(part))
    folder=root/Path(name).stem
    folder.mkdir(exist_ok=True)
    records=[]
    for i,raw in enumerate(paths,1):
        path=folder/f"{i:03}.jsonl"
        path.write_bytes(raw)
        records.append({"path":path.relative_to(root).as_posix(),"sha256":sha256(raw).hexdigest(),
                        "bytes":len(raw),"rows":len(raw.splitlines())})
    assert b"".join((root/r["path"]).read_bytes() for r in records)==payload
    return {"logical_filename":name,"bytes":len(payload),"rows":len(payload.splitlines()),
            "sha256":sha256(payload).hexdigest(),"parts":records}


if __name__=="__main__":
    probe=Path("PROBE")
    result={name:split(probe,name,1_200_000) for name in ("REQUESTS.jsonl","RAW.jsonl")}
    assert result["REQUESTS.jsonl"]["rows"]==load(probe/"RECEIPT.json")["points"]
    assert result["RAW.jsonl"]["rows"]==load(probe/"RECEIPT.json")["requests"]
    put_json(probe/"INDEX.json",result)
