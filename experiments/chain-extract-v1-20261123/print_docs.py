import json,sys
from pathlib import Path
q,lo,hi=sys.argv[1:]
d=json.loads((Path("inputs")/q/"PREPARED.json").read_bytes())
for r in d["rings"]:
 if not int(lo)<=r.get("stage",0)<=int(hi): continue
 print("RING",r["stage"])
 for c in r["calls"]:
  for hit in c["returned"]:
   if "snippet" in hit:
    print(hit["docid"],hit["snippet"])
