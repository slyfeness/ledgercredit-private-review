from pathlib import Path
prior=Path(__file__).resolve().parent.parent/"chain-v122-all14-20261125"
s=(prior/"verify_v122.py").read_text(encoding="utf-8")
s=s.replace("from v122_runner", "from v123_runner")
s=s.replace("from v121_filters import ground_answer","from v121_filters import ground_answer\nfrom v123_finalize import finish_ledger")
s=s.replace("checked, stray_count = 0,0", "checked, stray_count, doc_count = 0,0,0")
s=s.replace("views,_=prepare_returns", "views,return_text=prepare_returns")
s=s.replace('                assert tuple(row["calls"])==PHASES',
'''                assert tuple(row["calls"])==PHASES
                docs=views[t]["新文档"]
                per_doc=row["calls"]["Q2"]
                assert [c["docid"] for c in per_doc]==[str(d["docid"]) for d in docs]
                assert row["unjudged_q2_documents"]==[c["docid"] for c in per_doc if not c["passed"]]
                doc_count+=len(docs)
                by_doc=dict(zip((str(d["docid"]) for d in docs),docs,strict=True))
                ordered=[str(d["docid"]) for d in docs]
                seen_order=[ordered.index(ev["doc"]) for ev in rec["evidence"]]
                assert seen_order==sorted(seen_order)
                for ev in rec["evidence"]:
                    assert set(ev["sents"])<={s["id"] for s in by_doc[ev["doc"]]["sentences"]}
                assert [ev["key"] for ev in rec["evidence"]]==[f"E{j}@{t}" for j in range(1,len(rec["evidence"])+1)]''')
s=s.replace('                            assert user["返回句子"]==views[t]["新文档"]',
            '                            assert user["返回句子"]==[by_doc[call["docid"]]]\n'
            '                            if call["passed"]: assert len(call["parsed"]["facts"])<=3')
i=s.index('    assert checked==run')
s=s[:i]+'''            record={"query_id":case["query_id"],"group":case["group"],
                    "conditions":[co["id"] for co in case["conditions"]],
                    "steps":[row["record"] for row in rows]}
            scores=finish_ledger(record,return_text,meta[case["query_id"]]["gold"],meta[case["query_id"]]["t_belief"])
            assert json.loads(dump(scores["steps"]))==[row["derived"] for row in rows]
'''+s[i:]
s=s.replace('"stray_keys":stray_count}', '"stray_keys":stray_count,"q2_calls":doc_count}')
s=s.replace('{stray_count} stray keys")', '{stray_count} stray keys, {doc_count} Q2 document calls")')
Path("verify_v123.py").write_bytes(s.encode("utf-8"))
