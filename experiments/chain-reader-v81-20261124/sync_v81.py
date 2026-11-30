"""Emit explicit SFTP batches for the selected v8.1 artifact trees."""
from pathlib import Path
import sys

from run_v81 import OLD, HOLD, RUNS, load

root=Path.cwd()
mode,remote,control=sys.argv[1:4]
names=[]
def relative(*pieces):
    return "/".join(pieces)
if mode=="a1":
    names.append("A1_RECEIPT.json")
    for q in HOLD:
        for run in ("R1","R2"):
            names.extend(relative(directory,q+"__rep1",run+suffix) for directory,suffix in
                         (("SUBGOALS",".jsonl"),("COMPACT",".json"),("COMPACT",".md")))
elif mode in ("old","hold"):
    names.append(mode+"_RECEIPT.json")
    if mode=="hold":
        names.append("MEMORY.jsonl")
    for q in (OLD if mode=="old" else HOLD):
        names.extend(relative("READER",q+"__rep1",v+".jsonl") for v in RUNS)
elif mode=="pref":
    names.extend(("PROBE/PREFLIGHT.jsonl","PROBE/preflight-198873.log"))
elif mode=="probe":
    names.extend(("PROBE/REQUESTS.jsonl","PROBE/RAW.jsonl","PROBE/RECEIPT.json"))
elif mode=="seal":
    seal=load(root/"REF/SEAL.json")
    names.extend(["REF/SEAL.json",*seal["hashes"]])
    print(f'mkdir "{remote}/REF"')
    for name in names:
        print(f'put "{name}" "{remote}/{name}"')
    sys.exit(0)
else:
    raise ValueError(mode)
for name in names:
    path=root/name
    path.parent.mkdir(parents=True,exist_ok=True)
    print(f'get "{remote}/{name}" "{name}"')
