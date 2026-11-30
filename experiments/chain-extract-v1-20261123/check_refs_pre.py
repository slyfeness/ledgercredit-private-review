from pathlib import Path
import json
rows=json.loads(Path("ref_notes.json").read_bytes())
for q,manual in rows.items():
    d=json.loads((Path("inputs")/q/"PREPARED.json").read_bytes())
    last=d["rings"][-1]["formal_answer"]
    quotes=[manual["start"][2],*[r[4] for r in manual["calls"]],manual["final"][2]]
    for i,quote in enumerate(quotes):
        raw=d["quote_sources"][i]["thought"]
        texts=raw[-1:]+([last] if i==len(quotes)-1 else [])
        if quote and not any(quote in t for t in texts):
            print("quote missing",q,i)
        if len(quote.split())>20:
            print("quote too long",q,i)
    for i,r in enumerate(manual["calls"],1):
        novel={h["docid"] for c in d["rings"][i]["calls"] for h in c["returned"] if "snippet" in h}
        for doc,_ in r[1]:
            if doc not in novel:
                print("doc missing",q,i,doc)
print("precheck done")