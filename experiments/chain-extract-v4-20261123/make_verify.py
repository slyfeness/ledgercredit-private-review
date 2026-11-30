from pathlib import Path
p=Path("verify_v4.py")
s=(Path("C:/Users/24413/.codex/chain-extract-v3-20261123")/"verify_v3.py").read_text(encoding="utf-8")
a=s.index("from chain_extractor_v3 import")
b=s.index("from chain_extractor_whole",a)
s=s[:a]+'''from chain_extractor_v2 import obj
from chain_extractor_v3 import checked_ids, scope, state_view
from chain_extractor_v4 import check_claim, missing_checks, prepare_numbered, v4_prompts, whole_payload
'''+s[b:]
s=s.replace("from publish_v3 import RESULT_FILES","from publish_v4 import RESULT_FILES")
s=s.replace('Path("code/config_v3.json")','Path("code/config_v4.json")')
s=s.replace('prompts=read_prompts(Path("code"))','prompts=v4_prompts(Path("code"))')
s=s.replace('    rows=jsonl(ROOT/"CONDITIONS.jsonl")','''    cond_file=Path("C:/Users/24413/.codex/chain-extract-v3-20261123/results/CONDITIONS.jsonl")
    assert sha256(cond_file.read_bytes()).hexdigest()=="c308571c82b1eb1e7dd55436258a2c3bf35436dd406b3f9cd17bd6ef0156692c"
    rows=jsonl(cond_file)''')
a=s.index('        body={"question":question}')
b=s.index('        conditions=r["conditions"]',a)
s=s[:a]+s[b:]
s=s.replace('whole_payload(common,first,steps,answer,terminal)','whole_payload(common,first,steps,last,answer,terminal)')
a=s.index('                    allowed[("A",i)]=')
b=s.index('                    allowed[("B",i)]',a)
s=s[:a]+'''                    allowed[("A1",i)]=scope(s["before"])
                    allowed[("A2",i)]={sid:v[1] for sid,v in s["document_sentences"].items()}
'''+s[b:]
s=s.replace('available=allowed[key][cite["field"]] if cite["phase"]=="A" else allowed[key]','available=allowed[key]')
a=s.index('                phases={key:')
b=s.index('                assert_phase("F"',a)
s=s[:a]+'''                phases={key:list(values) for key,values in groupby(raw,lambda x:(x["phase"],x["stage"]))}
                expected_phases=[("S",0)]
                for i in step_ids:
                    expected_phases.extend((phase,i) for phase in ("A1","A2","B"))
                    record=states[i]["condition_followup"]
                    if record["requested"]:
                        expected_phases.append(("B_followup",i))
                    totals["S_condition_followups"]+=record["requested"]
                    totals["S_conditions_missing_after"]+=len(record["missing_after"])
                expected_phases.append(("F",final_number))
                assert list(phases)==expected_phases
                def assert_phase(phase,i,body):
                    tries=phases[phase,i]
                    assert len(tries) in ((1,) if phase=="B_followup" else (1,2,3,4))
                    assert [r["attempt"] for r in tries]==list(range(1,len(tries)+1))
                    assert all(r["error"]=="json_parse_failed" for r in tries[:-1])
                    for row in tries:
                        receipt(row,"B" if phase=="B_followup" else phase,body)
                    totals["S_parse_retries"]+=len(tries)-1
                    return tries[-1]
                assert_phase("S",0,{**common,"start_thinking":first})
                facts=[]
                for s in steps:
                    i=s["step"]
                    state=states[i-1]["state"]
                    pre=state_view(state,conditions)
                    head={**common,"state":pre,"queries":[c["query"] for c in s["calls"]]}
                    assert_phase("A1",i,{**head,"thinking_before":s["before"]})
                    assert_phase("A2",i,{**head,"returns":[{k:v for k,v in c.items() if k!="query"} for c in s["calls"]]})
                    facts.extend({"step":i,"fact":x["key"]} for x in cites
                                 if x["phase"]=="A2" and x["step"]==i and x["field"]=="new_facts" and x["applied"])
                    b={**common,"state":pre,"verified_facts":facts,"thinking_after":s["marker"] or s["after"]}
                    first_b=assert_phase("B",i,b)
                    followup=states[i]["condition_followup"]
                    before=missing_checks(obj(first_b["parsed"]),state["open"])
                    assert before==followup["missing_before"]
                    assert followup["requested"]==(bool(before) and not first_b["error"])
                    if followup["requested"]:
                        after=assert_phase("B_followup",i,{**b,"missing_condition_ids":before})
                        recovered=set(before)-set(missing_checks(obj(after["parsed"]),before)) if not after["error"] else set()
                        assert followup["missing_after"]==[k for k in before if k not in recovered]
                    else:
                        assert followup["missing_after"]==before
'''+s[b:]
s=s.replace('assert len(results)==8','assert len(results)==32')
p.write_text(s,encoding="utf-8",newline="\n")

from publish_v4 import RESULT_FILES
target=Path("C:/Users/24413/.codex/chain-extract-v4-20261123")
lines=[]
for f in sorted(RESULT_FILES):
    (target/"results"/f).parent.mkdir(parents=True,exist_ok=True)
    lines.append(f'get "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-extract-v4.tSobjd/delivery/{f}" "{target.as_posix()}/results/{f}"')
lines.append(f'get "/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-extract-v4.tSobjd/RESULT_HASHES.json" "{target.as_posix()}/RESULT_HASHES.json"')
Path("get-v4.sftp").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")
