from pathlib import Path
from hashlib import sha256
import json
root=Path.cwd()
verify=json.loads((root/"REPLAY_RECEIPT.json").read_bytes())
out=root/"delivery"
actual={path.relative_to(out).as_posix():sha256(path.read_bytes()).hexdigest()
        for path in out.rglob("*") if path.is_file()}
assert actual==verify["files"] and len(actual)==221
assert (verify["model_requests"],verify["runs"],verify["steps"])==(0,88,1038)
print(json.dumps({k:v for k,v in verify.items() if k!="files"},ensure_ascii=True))
