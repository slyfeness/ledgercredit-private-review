"""Check public prompt bytes against private v13 inputs before any upload."""
from pathlib import Path
import json, re, sys

from v131_input import inputs, prompts_from, read, digest
from v13_rules import write

control,old_control,source,work=map(Path,sys.argv[1:])
prompts=prompts_from(old_control)
assert all((control/f"prompt_{k}.txt").read_bytes()==p.encode() for k,p in prompts.items())
del prompts["Q0"]
old,new,meta=inputs(old_control,source)
gold=read(source/"GOLD_NEW.json")["gold"]
public="\n".join([*prompts.values(),(control/"ledger_v132_public.py").read_bytes().decode("utf-8")])
assert not re.search(r"(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BEGIN .*PRIVATE KEY)",public)
witnesses=[]
for case in old+new:
    q=case["query_id"]
    row=meta[q]
    witnesses += [row["question"],row.get("gold") or gold[q],row.get("answer_type"),case["formal_answer"]]
    witnesses.extend(co["text"] for co in case.get("conditions",[]))
    for step in case["steps"]:
        witnesses.extend(step["queries"])
        witnesses.extend(r["text"] for r in step["before"]+step["after"]+step["final_sentences"])
        witnesses.extend(v[1] for v in step["document_sentences"].values())
samples={w.strip() for w in witnesses if isinstance(w,str) and len(w.strip())>=20}
assert not any(w in public or json.dumps(w,ensure_ascii=False)[1:-1] in public for w in samples)
write(work/"PUBLIC_SCAN_RELEASE.json",{"files":{f"prompt_frozen_v13_Q{i}.txt":digest(control/f"prompt_Q{i}.txt") for i in range(1,6)} | {"ledger_v132.py":digest(control/"ledger_v132_public.py")},
                              "cases":len(old)+len(new),"privacy_scan_checks":len(samples)})
print(f"Verified prompt privacy against {len(samples)} distinct private spans",flush=True)
