from pathlib import Path
from hashlib import sha256
import json

base=Path("code")
p=base/"chain_extractor_v3.py"
s=Path("C:/Users/24413/.codex/chain-extract-v5-20261123/code/chain_extractor_v3.py").read_text(encoding="utf-8")
s=s.replace('phase, *, block_main=False):','phase, *, block_main=False, merge=None):')
s=s.replace('if eligible and (op != "新增" or match_text(name) not in names):','if eligible and (merge or op != "新增" or match_text(name) not in names):')
s=s.replace('    return state_after(initial, candidates, conditions, ids)','    if merge:\n        initial,candidates=merge(initial,candidates)\n    return state_after(initial, candidates, conditions, ids)')
s=s.replace('    prepare_case=protocol.prepare_numbered', '    merge=getattr(protocol,"merge_candidates",None)\n    finish=getattr(protocol,"render_final",None)\n    prepare_case=protocol.prepare_numbered')
s=s.replace('scope(first),"S")','scope(first),"S",merge=merge)')
s=s.replace('"B",block_main=conflict)','"B",block_main=conflict,merge=merge)')
s=s.replace('                states[-1]["condition_followup"]=followup','''                states[-1]["condition_followup"]=followup
                if finish:
                    states[-1]["unjudged_conditions"]=[{"id":key,"status":"未判断"} for key in followup["missing_after"]]''')
s=s.replace('            if a_error or b_error:\n                text.append',
'''            if states[-1].get("unjudged_conditions"):
                text.append("  - 未判断："+"、".join(row["id"] for row in states[-1]["unjudged_conditions"]))
            if a_error or b_error:
                text.append''')
s=s.replace('        text.extend(["## 终点","",', '''        if finish:
            final_text,final_fields=finish(end,terminal,cite,scope(answer),error)
            states[-1].update(final_fields)
        text.extend(["## 终点","",''')
s=s.replace('    return result\n\n\ndef main():','''    if finish:
        result.update(answer_kind=states[-1]["answer_kind"],
                      unjudged=sum(len(row.get("unjudged_conditions",[])) for row in states))
    return result


def main():''')
p.write_text(s,encoding="utf-8",newline="\n")
previous=json.loads(Path("C:/Users/24413/.codex/chain-extract-v5-20261123/PROMPT_HASHES.json").read_bytes())
for phase in ("S","A1","A2","B"):
    raw=(base/f"prompt_v5_{phase}.txt").read_bytes()
    assert sha256(raw).hexdigest()==previous[phase]
    (base/f"prompt_v6_{phase}.txt").write_bytes(raw)
hashes={phase:sha256((base/f"prompt_v6_{phase}.txt").read_bytes()).hexdigest() for phase in ("C","S","A1","A2","B","F")}
Path("PROMPT_HASHES.json").write_text(json.dumps(hashes,indent=2)+"\n",encoding="ascii")
(base/"config_v6.json").write_bytes((base/"config_v5.json").read_bytes())
print(json.dumps(hashes))
