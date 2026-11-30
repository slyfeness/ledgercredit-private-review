import json
from hashlib import sha256
from pathlib import Path
import re
import sys

sys.path.insert(0,"code")
from chain_extractor import prepare, load

selection=load(Path(sys.argv[1])/"SELECTION.json")
q=sys.argv[2]
start,stop=map(int,sys.argv[3:5])
source=Path("originals")
p=source/(q+".trajectory.json")
assert sha256(p.read_bytes()).hexdigest()==selection["traces"][q]["trace_sha256"]
terminal=load(source/(q+".TERMINAL.json"))
data=prepare(load(p),terminal,{"head":1000000,"tail":1000000})
print(terminal["status"])
pattern=re.compile(sys.argv[5],re.I) if len(sys.argv)>5 else None
seen=set()
print(data["rings"][0]["thinking"])
for i,ring in enumerate(r for r in data["rings"] if r["type"]=="call"):
    step=i+1
    show=start<=step<=stop
    if show:
        print(f"\n# {step}")
    for call in ring["calls"]:
        if show:
            print(call["query"],call["fed_to_model"])
        for doc in call["returned"]:
            text=doc.get("snippet") or doc.get("text") or ""
            if show and (doc["docid"],text) not in seen:
                if pattern:
                    excerpts=[line[:600] for line in text.splitlines() if pattern.search(line)]
                    print(doc["docid"]," / ".join(excerpts[:2]))
                else:
                    print(doc["docid"],text)
            seen.add((doc["docid"],text))
    if show:
        print(ring["thinking_after"])
print("Final",data["rings"][-1]["formal_answer"])
