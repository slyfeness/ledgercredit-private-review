from pathlib import Path
from hashlib import sha256
import json

base = Path("code")
path = base / "chain_extractor_v6.py"
s = path.read_text(encoding="utf-8")
s = s.replace("history,used_fallback):", "history,used_fallback,check=check_groups):")
s = s.replace('"validation":check_groups(question,clauses,value)', '"validation":check(question,clauses,value)')
s = s.replace("cfg,folder):", "cfg,folder,*,check=check_groups):")
s = s.replace("validation=check_groups(question,clauses,result)", "validation=check(question,clauses,result)")
s = s.replace("result,history,False)", "result,history,False,check)")
s = s.replace("saved_type),history,True)", "saved_type),history,True,check)")
path.write_text(s,encoding="utf-8",newline="\n")
path = base / "chain_extractor_v3.py"
s = path.read_text(encoding="utf-8")
s = s.replace('        save_state("start",0,error)', '''        save_state("start",0,error)
        if getattr(protocol,"records_start_claims",False):
            claims.extend(claim_rows(start,cite,scope(first),data["question"],corpus,"S",0,check_claims))''')
s = s.replace('                if ref and isinstance(fact,str) and fact.strip():','''                fact_conditions=getattr(protocol,"fact_conditions",None)
                if fact_conditions:
                    fact_conditions(item,row,ids)
                if ref and isinstance(fact,str) and fact.strip():''')
path.write_text(s,encoding="utf-8",newline="\n")
v6 = json.loads((base / "PROMPT_HASHES.json").read_bytes())
for phase in ("S","A1","B","F"):
    raw=(base/f"prompt_v6_{phase}.txt").read_bytes()
    assert sha256(raw).hexdigest()==v6[phase]
    (base/f"prompt_v7_{phase}.txt").write_bytes(raw)
digests={p:sha256((base/f"prompt_v7_{p}.txt").read_bytes()).hexdigest() for p in ("C","S","A1","A2","B","F")}
Path("PROMPT_HASHES_V7.json").write_text(json.dumps(digests,indent=2)+"\n",encoding="ascii")
(base/"config_v7.json").write_bytes((base/"config_v6.json").read_bytes())
