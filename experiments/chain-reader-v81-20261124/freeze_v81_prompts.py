from hashlib import sha256
import json
from pathlib import Path
import re
import sys

old=Path(sys.argv[1])/"code"
source=Path(sys.argv[2]).read_text(encoding="utf-8-sig")
start="【prompt_v81_R.txt 原文开始】\n"
read=source.split(start,1)[1].split("\n【原文结束】",1)[0]
new=next(s.strip(" \xa0") for s in source.splitlines() if s.strip(" \xa0").startswith("- 查询指向具体对象时："))
original=(old/"prompt_v8_A1.txt").read_text(encoding="utf-8")
lines=[s for s in original.splitlines() if s.startswith("- 查询指向具体对象时：")]
assert len(lines)==1
a1=original.replace(lines[0],new)
memory=(old/"prompt_v8_M.txt").read_bytes()
p=Path("code")
prompts={"A1":a1.encode(),"R":read.encode(),"M":memory}
for phase,b in prompts.items():
    (p/f"prompt_v81_{phase}.txt").write_bytes(b)
Path("PROMPT_HASHES.json").write_text(json.dumps({k:sha256(v).hexdigest() for k,v in prompts.items()},indent=2)+"\n",encoding="ascii")
