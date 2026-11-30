from pathlib import Path
import json
from v122_inputs import load_cases
base=Path.cwd()
cases, meta=load_cases(base.parent/"chain-v122-all14-20261125"/"input")
files=[(p.name,p.read_text(encoding="utf-8")) for p in [*base.glob("prompt_v123_Q*.txt"),base/"ledger_v123.py"]]
for case in cases:
    q=case["query_id"]
    tagged=[(k,meta[q][k]) for k in ("question","gold","answer_type")]+[("formal_answer",case["formal_answer"])]
    tagged.extend(("condition",r["text"]) for r in case["conditions"])
    for t in case["steps"]:
        tagged.extend(("query",x) for x in t["queries"])
        tagged.extend(("thought_or_final",r["text"]) for r in t["before"]+t["after"]+t["final_sentences"])
        tagged.extend(("document",v[1]) for v in t["document_sentences"].values())
    hits=set()
    for k,x in tagged:
        if not isinstance(x,str) or len(x.strip())<20:
            continue
        for name, body in files:
            for raw in (x.strip(),json.dumps(x.strip(),ensure_ascii=False)[1:-1]):
                i=body.find(raw)
                if i>=0:
                    hits.add((k,name,1+body.count("\n",0,i),len(raw)))
    if hits:
        print(q,sorted(hits))
