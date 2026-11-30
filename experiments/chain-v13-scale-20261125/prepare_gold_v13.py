"""Extract only selected train IDs from the hashed legacy answer vault."""
from hashlib import sha256
from pathlib import Path
import json,re

from v122_inputs import check_split
root=Path.cwd()
file=Path(r"C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/V31_REVIEW20_COMPLETE/work_bcp/GOLD.json")
train=check_split(root.parent/"chain-v122-all14-20261125/input/split.json")
ids=[v["query_id"] for v in json.loads((root/"SELECTION_v13.json").read_bytes())["selected"]]
assert len(ids)==30 and len(set(ids))==30 and set(ids)<=train
raw=file.read_bytes()
digest=sha256(raw).hexdigest()
assert digest=="c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"
values=raw.split(b'"provenance"',1)[0]
lit=rb'"(?:[^"\\]|\\.)*"'
term=lit+rb'|\[\s*(?:'+lit+rb'\s*,\s*)*'+lit+rb'\s*\]'
gold={}
for q in ids:
    found=re.findall(rb'(?<!\\)"'+q.encode()+rb'"\s*:\s*('+term+rb')',values)
    assert len(found)==1,q
    value=json.loads(found[0])
    if isinstance(value,list):
        assert len(value)==1,q
        value=value[0]
    assert isinstance(value,str) and value.strip(),q
    gold[q]=value
(root/"GOLD_NEW.json").write_text(json.dumps({"source_sha256":digest,"gold":gold},ensure_ascii=False)+"\n",
                                  encoding="utf-8",newline="\n")
print("Train-only gold rows",len(gold))
