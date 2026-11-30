import json,sys
from pathlib import Path
q=sys.argv[1]
opts=sys.argv[2:]
root=Path("inputs")/q
d=json.loads((root/"PREPARED.json").read_bytes())
print("QUESTION",d["question"])
p=root/"CONDITIONS.json"
if p.exists():
    print("CONDITIONS",p.read_text(encoding="utf-8").strip())
first=int(opts[0]) if opts and opts[0].isdigit() else 0
last=int(opts[1]) if len(opts)>1 and opts[1].isdigit() else len(d["rings"])-1
all_doc="all" in opts
for i in range(first,last+1):
    r=d["rings"][i]
    print("\nRING",i,r["type"])
    if r["type"]=="call":
        print("BEFORE",d["quote_sources"][i]["thought"][0])
        for c in r["calls"]:
            print("QUERY",c["query"],c["fed_to_model"])
            for h in c["returned"]:
                print("DOC",h["docid"],h["title"],h.get("previous_seen_rings",""))
                if all_doc and "snippet" in h:
                    print(h["snippet"])
        print("AFTER",d["quote_sources"][i]["thought"][-1] if len(d["quote_sources"][i]["thought"])>1 else r["thinking_after"])
    else:
        print(d["quote_sources"][i]["thought"][0])
        if r["type"]=="final":
            print("ANSWER",r["formal_answer"],r["termination_reason"])
