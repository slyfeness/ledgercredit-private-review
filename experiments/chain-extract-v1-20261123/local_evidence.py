import json,re,sys
from pathlib import Path
d=json.loads((Path("inputs")/sys.argv[1]/"PREPARED.json").read_bytes())
m=re.compile(sys.argv[2],re.I)
for r in d["rings"]:
 if r["type"]!="call":continue
 print("\nRING",r["stage"])
 for c in r["calls"]:
  for x in c["returned"]:
   text=x.get("snippet","")
   matches=list(m.finditer(text))
   if matches:
    print(x["docid"],str(x["title"])[:100], " :: ".join(text[max(a.start()-100,0):a.end()+130].strip().replace("\n"," ") for a in matches[:3]))
