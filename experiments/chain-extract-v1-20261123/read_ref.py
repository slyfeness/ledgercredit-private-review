from pathlib import Path
import sys,json
q=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else "overview"
p=Path("inputs")/q
d=json.loads((p/"PREPARED.json").read_bytes())
print("QUESTION",d["question"])
if (p/"CONDITIONS.json").is_file(): print("CONDITIONS",(p/"CONDITIONS.json").read_text(encoding="utf-8"))
for i,r in enumerate(d["rings"]):
    if mode.isdigit() and i!=int(mode): continue
    if r["type"]=="call":
        st=d["quote_sources"][i]
        print(f"\n{i}",*[c["query"] for c in r["calls"]],sep=" | ")
        if mode!="think":
            for call in r["calls"]:
                for hit in call["returned"]:
                    print("D",hit["docid"],hit["title"],hit.get("previous_seen_rings",""))
                    if mode.isdigit() and "snippet" in hit: print(hit["snippet"])
        nxt=st["thought"][1] if len(st["thought"])>1 else r["thinking_after"]
        print("NEXT",nxt.strip())
    else:
        print(f"\n{i}",r["type"], r.get("formal_answer",""),r.get("termination_reason",""))
        if r["type"]=="start": print(d["quote_sources"][i]["thought"][0])
