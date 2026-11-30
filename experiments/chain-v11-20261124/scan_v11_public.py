from v11_runner import *
from hashlib import sha256
from collections import Counter
root=Path.cwd()
cases,meta,_=frozen_inputs(root,root/"input")
checks=[]
files={name:(root/name).read_text(encoding="utf-8") for name in HASHES if name.startswith("prompt_v11_") or name=="ledger_v11.py"}
for case in cases:
    row=meta[case["query_id"]]
    for name in ("question","gold"):
        checks.append((name,row[name]))
    checks.append(("formal_answer",case["formal_answer"]))
    checks.extend(("cond",c["text"]) for c in case["conditions"])
    for step in case["steps"]:
        checks.extend(("query",q) for q in step["queries"])
        checks.extend(("thought",x["text"]) for x in step["before"]+step["after"]+step["final_sentences"])
        checks.extend(("doc",v[1]) for v in step["document_sentences"].values())
found=set()
for kind,text in checks:
    if not isinstance(text,str) or len(text.strip())<20: continue
    v=text.strip()
    for filename,source in files.items():
        for choice in set((v,json.dumps(v,ensure_ascii=False)[1:-1])):
            index=source.find(choice)
            if index>=0:
                found.add((kind,len(v),sum(ch.isalnum() for ch in v),sha256(v.encode()).hexdigest()[:10],filename, source.count("\n",0,index)+1))
for x in sorted(found): print(x)
