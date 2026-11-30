from pathlib import Path
prior=Path.cwd().parent/"chain-v123-all14-20261125"
s=(prior/"verify_v123.py").read_text(encoding="utf-8")
s=s.replace("from v122_inputs import load_cases", "from v13_input import inputs, prompts_from")
s=s.replace("from v123_runner import (PHASES,WIRE,prompts_from,prepare_returns,calls_of,atomic,dump)",
'''from v13_pair import PHASES,prepare_returns,calls_of,atomic,dump
from v13_q0 import WIRE
from v13_rules import confidence, validate_q0
from v13_main_resume import mark_chain
import ledger_v123 as ledger''')
start=s.index("    cases,meta=load_cases")
end=s.index("    for case in cases:",start)
s=s[:start]+'''    old,new,meta=inputs(control,work)
    cases=old+new
    cols=read(work/"CONDITIONS_v13_new.json")
    gold=read(work/"GOLD_NEW.json")["gold"]
    q0=read(work/"Q0_CALLS.json")
    assert set(q0)=={c["query_id"] for c in cases}
    assert "medium 补跑" in (work/"Q0_COMPARE_14.md").read_text(encoding="utf-8")
    q0_requests=0
    for case in cases:
        q=case["query_id"]
        call=q0[q]
        if call["passed"]: assert not validate_q0(call["parsed"])
        assert len(call["attempts"])==(2 if q=="183" else 1)
        if q!="183":
            frozen=read(work.parent/"q0_results"/(q+".json"))
            assert all(call[k]==frozen[k] for k in ("parsed","passed","attempts"))
        for index,a in enumerate(call["attempts"]):
            req=a["receipt"]["request"]
            assert req["messages"][0]["content"]==prompts["Q0"]
            assert json.loads(req["messages"][1]["content"])=={"题目原文":meta[q]["question"]}
            assert all(req[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens"))
            assert req["reasoning_effort"]==("medium" if index else "high")
            q0_requests+=1
            if index:
                old_req=call["attempts"][0]["receipt"]["request"]
                assert call["attempts"][0]["receipt"]["finish_reason"]=="length"
                assert req=={**old_req,"reasoning_effort":"medium"}
    assert q0_requests==45
    for case in new:
        q=case["query_id"]
        assert cols[q]["passed"]
        assert cols[q]["parsed"]==q0[q]["parsed"]
        case["conditions"]=cols[q]["parsed"]["conditions"]
        meta[q].update(answer_type=cols[q]["parsed"]["answer_type"],gold=gold[q])
    run=read(work/"RUN_RECEIPT.json")
    expected_steps=2*sum(len(case["steps"]) for case in cases)
    assert run["status"]=="completed" and (run["runs"],run["pairs"],run["stages"])==(88,44,expected_steps)
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
    files=work/"results"
    checked, stray_count, doc_count, fallback_count = q0_requests,0,0,1
'''+s[end:]
s=s.replace('        for variant in ("a","b"):', '        paired={}\n        for variant in ("a","b"):')
s=s.replace('            chain=(files/', '            paired[variant]=rows\n            chain=(files/')
s=s.replace('                all_strays=[]', '''
                assert row["fallback_medium"] == any(c["fallback_medium"] for _,c in calls_of(row))
                all_strays=[]''')
a=s.index('                    assert 1<=len(call')
b=s.index('                        expected=prompts',a)
s=s[:a]+'''                    attempts=call["attempts"]
                    assert 1<=len(attempts)<=6
                    assert call["fallback_medium"] == any(a["fallback_medium"] for a in attempts)
                    assert call["fallback_medium_count"] == sum(a["fallback_medium"] for a in attempts)
                    for ix,attempt in enumerate(attempts):
                        r=attempt["receipt"]
                        request=r["request"]
                        assert all(request[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens"))
                        if attempt["fallback_medium"]:
                            fallback_count+=1
                            assert ix>0
                            high=attempts[ix-1]
                            assert not high["fallback_medium"] and high["receipt"]["finish_reason"]=="length"
                            assert request=={**high["receipt"]["request"],"reasoning_effort":"medium"}
                            if r["finish_reason"]=="length":
                                assert ix==len(attempts)-1 and not call["passed"]
                        else:
                            assert request["reasoning_effort"]=="high"
                            if r["finish_reason"]=="length":
                                assert ix+1<len(attempts) and attempts[ix+1]["fallback_medium"]
'''+s[b:]
s=s.replace('isinstance(raw,dict) and not r["error"] else []',
            'isinstance(raw,dict) and not r["error"] and r["finish_reason"]!="length" else []')
a=s.index('    assert checked==run')
s=s[:a]+'''            pristine=ledger.render(record,scores,f"{tid} · {variant}")
            if variant=="b":
                assert pristine==chain
            else:
                chain_a,pristine_a=chain,pristine
        conf=confidence(paired["a"],paired["b"])
        actual=[json.loads(l) for l in (files/"CONFIDENCE"/tid/"CONFIDENCE.jsonl").read_bytes().splitlines()]
        assert conf==actual and mark_chain(pristine_a,conf)==chain_a
'''+s[a:]
s=s.replace('    assert len(hashes)==56','    assert len(hashes)==220')
s=s.replace('"q2_calls":doc_count})','"q2_calls":doc_count,"fallback_medium":fallback_count})')
s=s.replace('28 chains, 308 stages, {stray_count} stray keys, {doc_count} Q2 document calls',
            '88 chains, {expected_steps} stages, {stray_count} stray keys, {doc_count} Q2 document calls, {fallback_count} fallbacks')
Path("verify_v13_resume.py").write_bytes(s.encode("utf-8"))
