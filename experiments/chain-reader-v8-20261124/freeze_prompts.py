from hashlib import sha256
import json
from pathlib import Path
import sys

attachment=Path(sys.argv[1]).read_text(encoding="utf-8-sig")
out=Path("code")
hashes={}
for phase in ("A1","R","M"):
    name=f"prompt_v8_{phase}.txt"
    start=f"【{name} 原文开始】\n"
    prompt=attachment.split(start,1)[1].split("\n【原文结束】",1)[0]
    raw=prompt.encode("utf-8")
    (out/name).write_bytes(raw)
    hashes[phase]=sha256(raw).hexdigest()
Path("PROMPT_HASHES.json").write_text(json.dumps(hashes,indent=2)+"\n",encoding="ascii")
print(hashes)
