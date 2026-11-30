from pathlib import Path
prior=Path.cwd().parent/"chain-v13-scale-20261125"
s=(prior/"verify_v13_resume.py").read_text(encoding="utf-8")
s=s.replace("v13_input","v131_input").replace("v13_pair","v131_pair").replace("from v13_q0","from v131_q0")
s=s.replace("from v13_rules import confidence, validate_q0","from v13_rules import confidence\nfrom v131_rules import prior_candidates, validate_q0")
s=s.replace("from v13_main_resume","from v131_main").replace("ledger_v123","ledger_v131").replace("from v123_finalize","from v131_finalize")
s=s.replace("CONDITIONS_v13_new.json","CONDITIONS_v131_new.json")
s=s.replace("fallback_medium","truncation_retry").replace("fallback_count","retry_count")
start=s.index('    assert "medium 补跑"')
end=s.index("    files=work/",start)
s=s[:start]+'''    q0_requests,q0_retries=0,0
    for case in cases:
        q=case["query_id"]
        call=q0[q]
        if call["passed"]:
            assert not validate_q0(call["parsed"])
        attempts=call["attempts"]
        assert 1<=len(attempts)<=6
        for ix,a in enumerate(attempts):
            req=a["receipt"]["request"]
            assert req["messages"][0]["content"]==prompts["Q0"]
            body=json.loads(req["messages"][1]["content"])
            assert set(body)<={"题目原文","上一次校验错误"}
            assert body["题目原文"]==meta[q]["question"]
            assert all(req[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens","reasoning_effort"))
            q0_requests+=1
            finish=a["receipt"]["finish_reason"]
            if a["truncation_retry"]:
                assert ix>0
                high=attempts[ix-1]
                assert not high["truncation_retry"] and high["receipt"]["finish_reason"]=="length"
                assert req==high["receipt"]["request"]
                if finish=="length": assert ix==len(attempts)-1 and not call["passed"]
                q0_retries+=1
            elif finish=="length":
                assert ix+1<len(attempts) and attempts[ix+1]["truncation_retry"]
    assert len(q0)==44 and q0_requests==read(work/"Q0_RECEIPT.json")["requests"]
    for case in new:
        q=case["query_id"]
        assert cols[q]==q0[q]
        if cols[q]["passed"]:
            case["conditions"]=cols[q]["parsed"]["conditions"]
            meta[q].update(answer_type=cols[q]["parsed"]["answer_type"],gold=gold[q])
    cases=old+[c for c in new if cols[c["query_id"]]["passed"]]
    run=read(work/"RUN_RECEIPT.json")
    expected_steps=2*sum(len(case["steps"]) for case in cases)
    assert (run["runs"],run["pairs"],run["stages"])==(2*len(cases),len(cases),expected_steps)
    assert run["unjudged_q0"]==[c["query_id"] for c in new if not cols[c["query_id"]]["passed"]]
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
'''+s[end:]
s=s.replace('= q0_requests,0,0,1','= q0_requests,0,0,q0_retries')
s=s.replace('assert request=={**high["receipt"]["request"],"reasoning_effort":"medium"}',
            'assert request==high["receipt"]["request"]')
s=s.replace('assert request["reasoning_effort"]=="high"','assert request["reasoning_effort"]=="medium"')
s=s.replace('                            assert user["本步目标"]==rec["targets"]',
'''                            assert user["本步目标"]==rec["targets"]
                            expected_candidates=prior_candidates([prev["record"] for prev in rows[:i]])
                            assert user["已提到的候选"]==row["prior_candidates_q2"]==expected_candidates''')
s=s.replace('    assert len(hashes)==220','    assert len(hashes)==5*len(cases)')
s=s.replace('88 chains, {expected_steps}', '{2*len(cases)} chains, {expected_steps}')
s=s.replace('{retry_count} fallbacks','{retry_count} exact-config length retries')
assert '=="high"' not in s and "q0_retries" in s and "==45" not in s
Path("verify_v131.py").write_bytes(s.encode("utf-8"))
