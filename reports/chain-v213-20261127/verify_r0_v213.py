"""Hash all frozen R0 request bodies independently of the live Q/V workload."""
from pathlib import Path
import sys

from ledger_v201 import role_request
from qwen_v201 import wire
from replay_v212 import digest
from run_v201 import case_conditions, read, role_key, role_plan, save, split_groups

archive, conditions, prompt_file, old_r0, old_roster, output = map(Path,sys.argv[1:])
prompts=prompt_file.read_text(encoding="utf8")
cases={(g,q):dict(question=case["question"],conditions=case_conditions(case,g,q,conditions)[0])
       for g,items in split_groups(read(archive)).items() for q,case in items.items()}
contexts,_=role_plan(cases)
verified={}
for case in contexts.values():
    key=role_key(case)
    receipt=read(old_r0/f"{key}.json")
    request=wire(prompts,role_request(case),"microcot")
    signature=digest(request)
    assert receipt["kind"]=="R0" and receipt["error"] is None
    assert all(digest(a["request"])==signature for a in receipt["attempts"])
    verified[key]=signature
assert len(verified)==45 and set(verified)=={r["cache_key"] for r in read(old_roster)}
save(output,dict(requests=45,inconsistencies=0,request_sha256=verified))
print("Frozen R0 request SHA-256 checks 45/45.",flush=True)
