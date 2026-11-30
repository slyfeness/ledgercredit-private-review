from pathlib import Path
src=Path("v13_main.py").read_text(encoding="utf-8")
src=src.replace("import v123_runner as pair_runner","import v13_pair as pair_runner")
src=src.replace("from v13_rules import TruncationGuard, StopRequested, confidence,write","from v13_rules import confidence,write")
src=src.replace('    guard=TruncationGuard(work,judge)\n    guard.stats["Q0"]=dict(q0_run["attempt_counts"]["Q0"])\n','')
src=src.replace("v,url,prompts,guard,q2_pool","v,url,prompts,judge,q2_pool")
src=src.replace('            try:\n                rows=future.result()\n            except StopRequested:\n                continue\n','            rows=future.result()\n')
src=src.replace('    model_requests=sum(r["completed"] for r in guard.stats.values())',
'''    calls=(call for rows in done.values() for row in rows for _,call in pair_runner.calls_of(row))
    new_requests=sum(len(c["attempts"]) for c in calls)
    model_requests=new_requests+q0_run["requests"]''')
src=src.replace('    status="truncation_gate" if guard.triggered else "completed" if pairs==44 else "unjudged_q0"',
'''    assert pairs==44
    current_cache=prefix_delta(q0_run["prefix_before"],prefix_snapshot(urls))
    initial_cache=q0_run["initial_prefix_cache"]
    hits=current_cache["hits"]+initial_cache["hits"]
    queries=current_cache["queries"]+initial_cache["queries"]''')
a=src.index('    report={"status":status')
b=src.index('    write(work/"RUN_RECEIPT.json"',a)
src=src[:a]+'''    report={"status":"completed","runs":len(done),"pairs":pairs,"stages":sum(map(len,done.values())),
            "model_requests":model_requests,"chain_requests":new_requests,"chain_seconds":elapsed,
            "q0_seconds":round(q0_run["seconds"]+q0_run["initial_seconds"],2),
            "prefix_cache":{"hits":hits,"queries":queries,"hit_rate":hits/queries},
            "prefix_cache_initial_q0":initial_cache,"prefix_cache_resume":current_cache}
'''+src[b:]
assert "TruncationGuard" not in src and "guard" not in src
Path("v13_main_resume.py").write_bytes(src.encode("utf-8"))
