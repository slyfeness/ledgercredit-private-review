"""Print an SFTP batch for the validated v10 output allowlist."""
import json
from pathlib import Path
import sys


root=Path.cwd()
remote=sys.argv[1]
mode=sys.argv[2]
files=["EXECUTION_RECEIPT.json","RAW_INDEX.json","SERVICE_RECEIPT.json","IDLE_CHECK.json"] if mode=="meta" else []
if mode=="results":
    index=json.loads((root/"RAW_INDEX.json").read_bytes())
    run=json.loads((root/"EXECUTION_RECEIPT.json").read_bytes())
    files.extend(f'INFERENCE/{r["trajectory"]}/{r["run"]}.jsonl' for r in run["runs"])
    files.extend(p["path"] for p in index["files"])
for name in files:
    (root/name).parent.mkdir(parents=True,exist_ok=True)
    print(f'get "{remote}/{name}" "{name}"')
