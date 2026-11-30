from pathlib import Path
root=Path.cwd()
old=root.parent/"chain-v13-scale-20261125"
v123=root.parent/"chain-v123-all14-20261125"
s=(old/"v13_pair.py").read_text(encoding="utf-8")
s=s.replace("from v123_finalize import finish_ledger","from v131_finalize import finish_ledger")
s=s.replace("from v13_checked import checked, checked_q3","from v131_checked import checked, checked_q3\nfrom v131_rules import prior_candidates")
s=s.replace("import ledger_v123 as ledger","import ledger_v131 as ledger")
s=s.replace('        payload = {**common, "本步目标": targets}',
'''        candidates=prior_candidates(records["steps"])
        payload = {**common, "本步目标": targets, "已提到的候选": candidates}''')
s=s.replace('        row["fallback_medium"] = any(call["fallback_medium"] for _,call in calls_of(row))',
'''        row["prior_candidates_q2"] = candidates
        row["truncation_retry"] = any(call["truncation_retry"] for _,call in calls_of(row))''')
assert "fallback_medium" not in s and "prior_candidates_q2" in s
(root/"v131_pair.py").write_bytes(s.encode("utf-8"))
s=(v123/"v123_finalize.py").read_text(encoding="utf-8")
s=s.replace("import ledger_v123 as ledger","import ledger_v131 as ledger")
(root/"v131_finalize.py").write_bytes(s.encode("utf-8"))
s=(old/"v13_main_resume.py").read_text(encoding="utf-8")
s=s.replace("import v13_pair as pair_runner","import v131_pair as pair_runner")
s=s.replace("from v13_input","from v131_input").replace("from v13_q0 import WIRE","from v131_q0 import WIRE")
s=s.replace("CONDITIONS_v13_new.json","CONDITIONS_v131_new.json")
s=s.replace('    assert pairs==44','    assert pairs==len(selected)==44-len(q0_run["unjudged_new"])')
a=s.index('    current_cache=prefix_delta')
b=s.index('    write(work/"RUN_RECEIPT.json"',a)
s=s[:a]+'''    cache=prefix_delta(q0_run["prefix_before"],prefix_snapshot(urls))
    report={"status":"completed" if pairs==44 else "unjudged_q0","runs":len(done),"pairs":pairs,
            "stages":sum(map(len,done.values())),"model_requests":model_requests,
            "chain_requests":new_requests,"chain_seconds":elapsed,
            "q0_seconds":q0_run["seconds"],"prefix_cache":cache,"unjudged_q0":q0_run["unjudged_new"]}
'''+s[b:]
(root/"v131_main.py").write_bytes(s.encode("utf-8"))
