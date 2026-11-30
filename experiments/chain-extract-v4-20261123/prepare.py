from pathlib import Path
import json
from hashlib import sha256

base=Path("code")
p=base/"chain_extractor_v3.py"
s=Path("C:/Users/24413/.codex/chain-extract-v3-20261123/code/chain_extractor_v3.py").read_text(encoding="utf-8")
s=s.replace('def claim_rows(answer, cite, allowed, question, corpus, phase, step):',
            'def claim_rows(answer, cite, allowed, question, corpus, phase, step, auditor=check_claim):')
s=s.replace('**check_claim(claim, refs, question, corpus)','**auditor(claim, refs, question, corpus)')
s=s.replace('def run_case(data, conditions, prompts, cfg, out, group, progress=None):',
            'def run_case(data, conditions, prompts, cfg, out, group, progress=None, *, protocol=None):')
s=s.replace('    first, steps, last, answer, terminal = prepare_numbered(data, group)',
'''    prepare_case=protocol.prepare_numbered if protocol else prepare_numbered
    check_claims=protocol.check_claim if protocol else check_claim
    first, steps, last, answer, terminal = prepare_case(data, group)''')
s=s.replace('''        result, error, attempts = judge(cache, f"{stage}-{phase}", prompts[phase], payload, cfg,
                                        extended_max_tokens=extended)''',
'''        followup=phase=="B_followup"
        result, error, attempts = judge(cache, f"{stage}-{phase}", prompts["B" if followup else phase], payload, cfg,
                                        max_retries=0 if followup else 3, extended_max_tokens=extended)''')
s=s.replace('''        result,error=call("W",None,whole_payload(common,first,steps,answer,terminal))''',
'''        payload=protocol.whole_payload(common,first,steps,last,answer,terminal) if protocol else (
            whole_payload(common,first,steps,answer,terminal))
        result,error=call("W",None,payload)''')
s=s.replace('''            a,a_error=response("A",i,{**common,"state":view,"thinking_before":step["before"],"calls":step["calls"]})
            cite_a=cites_for(cites,"A",i)''',
'''            if protocol:
                a,a_error=protocol.step_action(response,i,common,view,step)
            else:
                a,a_error=response("A",i,{**common,"state":view,"thinking_before":step["before"],"calls":step["calls"]})
            cite_plan=cites_for(cites,"A1" if protocol else "A",i)
            cite_a=cites_for(cites,"A2" if protocol else "A",i)''')
s=s.replace('''            planrefs,_=cite_a("plan_ids",''','''            planrefs,_=cite_plan("plan_ids",''')
s=s.replace('''            b,b_error=response("B",i,{**common,"state":view,"verified_facts":facts,
                                     "thinking_after":step["marker"] or step["after"]})''',
'''            b_payload={**common,"state":view,"verified_facts":facts,
                       "thinking_after":step["marker"] or step["after"]}
            b,b_error=response("B",i,b_payload)
            followup=None
            if protocol and group=="S":
                b,followup=protocol.follow_up(call,i,b_payload,b,before["open"],b_error)''')
s=s.replace('''data["question"],corpus,"B",i)''','''data["question"],corpus,"B",i,check_claims)''')
s=s.replace('''data["question"],corpus,"F",i)''','''data["question"],corpus,"F",i,check_claims)''')
s=s.replace('''            save_state("call",i,a_error or b_error)''',
'''            save_state("call",i,a_error or b_error)
            if followup is not None:
                states[-1]["condition_followup"]=followup''')
s=s.replace('''            if a.get("plan_match")=="不一致":''',
'''            if protocol:
                text.append(f'  - 计划一致性：{citations_line(a.get("plan_match"),planrefs)}')
            if a.get("plan_match")=="不一致":''')
s=s.replace('''    return {"raw":raw,"steps":len(steps),"whole_failed":failed,"step_check":check,''',
'''    result={"raw":raw,"steps":len(steps),"whole_failed":failed,"step_check":check,''')
s=s.replace('''            "claims":dict(Counter(row["status"] for row in claims))}''',
'''            "claims":dict(Counter(row["status"] for row in claims))}
    if protocol:
        followups=[row["condition_followup"] for row in states if "condition_followup" in row]
        errors=Counter()
        for row in cites:
            errors[row["field"]]+=len(row["invalid_ids"])
        result.update(condition_followups=sum(r["requested"] for r in followups),
                      missing_before=sum(len(r["missing_before"]) for r in followups),
                      missing_after=sum(len(r["missing_after"]) for r in followups),
                      bad_ids_by_field={field:n for field,n in errors.items() if n})
    return result''')
p.write_text(s,encoding="utf-8",newline="\n")
task=Path("C:/Users/24413/.codex/attachments/96286bce-1704-421e-a3b4-d05b816d0e12/已粘贴的文本.txt").read_text(encoding="utf-8")
markers=["【S 起点】","【A1 动作】","【A2 返回】","【B 结论与状态】","【F 终点】","【W 整条读取】","## 设置"]
hashes={}
for name,start,end in zip(("S","A1","A2","B","F","W"),markers,markers[1:]):
    raw=task.split(start+"\n",1)[1].split("\n\n"+end,1)[0].encode("utf-8")
    (base/f"prompt_v4_{name}.txt").write_bytes(raw)
    hashes[name]=sha256(raw).hexdigest()
raw=(base/"prompt_v3_C.txt").read_bytes()
(base/"prompt_v4_C.txt").write_bytes(raw)
hashes["C"]=sha256(raw).hexdigest()
Path("PROMPT_HASHES.json").write_text(json.dumps(hashes,indent=2)+"\n",encoding="ascii")
cfg=json.loads((base/"config_v3.json").read_bytes())
(base/"config_v4.json").write_text(json.dumps(cfg,indent=2)+"\n",encoding="utf-8")
print(json.dumps(hashes))
