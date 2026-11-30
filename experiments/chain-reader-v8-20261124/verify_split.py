from hashlib import sha256
import json
from pathlib import Path
f=Path("split.json").read_bytes()
s=json.loads(f)
ids={"170","528","688","266","231","55","694","1247"}
assert sha256(f).hexdigest()=="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
train,test=(set(map(str,s[key])) for key in ("train","test"))
assert (len(train),len(test))==(664,166) and not train&test
assert not ids&test and ids<=train, "sample violates frozen split"
print("training sample verified 8/8")
