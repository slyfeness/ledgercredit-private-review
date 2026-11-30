from pathlib import Path
import json,sys
from v13_input import inputs,prompts_from,read
control,work=map(Path,sys.argv[1:])
old,new,meta=inputs(control,work)
gold=read(work/"GOLD_NEW.json")["gold"]
prompts=prompts_from(control)
for case in old+new:
    q=case["query_id"]
    row=meta[q]
    tagged=[("question",row["question"]),("gold",row.get("gold") or gold[q]),
            ("answer_type",row.get("answer_type")),("final",case["formal_answer"])]
    tagged.extend(("conditions",co["text"]) for co in case.get("conditions",[]))
    for step in case["steps"]:
        tagged.extend(("query",v) for v in step["queries"])
        tagged.extend(("thought_or_final",r["text"]) for r in step["before"]+step["after"]+step["final_sentences"])
        tagged.extend(("document",v[1]) for v in step["document_sentences"].values())
    hits=set()
    for category, w in tagged:
        if not isinstance(w,str) or len(w.strip())<20:
            continue
        for call,text in prompts.items():
            for raw in (w.strip(),json.dumps(w.strip(),ensure_ascii=False)[1:-1]):
                i=text.find(raw)
                if i>=0:
                    hits.add((category,call,text.count("\n",0,i)+1,len(raw)))
    if hits:
        print(q,sorted(hits))
