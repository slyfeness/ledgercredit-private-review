from pathlib import Path
base = Path(r"C:/Users/24413/.codex/chain-v11-20261124/v11_runner.py").read_text(encoding="utf-8")
base=base.replace("import ledger_v11 as ledger","from v111_normalize import ledger, normalize_action, normalize_b2, checked_b2")
base=base.replace("prompt_v11_","prompt_v111_").replace("ledger_v11.py","ledger_v111.py")
for before,after in {
"89561ca1c2debbeffa71745724f36dcc9a228e5cddfd6b476a901112bd11e5a8":"4bef13bf491f8c3e8a9c52e8475211da29bf004f98f4505056b87ef1795216fb",
"01d45c198ecdc32d9ee9565232820470973bbaf5878b488f15a39636a4d27d17":"b1f05f5482bda64f99ab0e0416e67979abd039275e33259b2b1c3145bf2b80dd",
"087fa24fceb0663d32839ec985a0c2460d6d3edce500b9a6183848b117f925bf":"328062da20021973867dd0fbe0779c7d61cbb1df620387f90b2b5d05cbcbe190",
"4ab0894c7a91ae12ecd73b08ed95c63f981760fa9dae23dd2dce44c97867db60":"6eee336b3be4b24284e23cff2a25a82febfe640e5e740e6d101b485629bf0e7e"}.items():
    assert before in base
    base=base.replace(before,after)
base=base.replace('            string(row, "restriction", optional=True)','')
start=base.index("    else:\n        seen = []")
end=base.index("    return list(dict.fromkeys(errors))",start)
base=base[:start]+base[end:]
start=base.index("STOPWORDS")
end=base.index("def execute(",start)
base=base[:start]+base[end:]
base=base.replace('            "调用前思考": step["before"], "本次查询": step["queries"],\n            "查询里题目原文没有的词": query_only_words(step["queries"], metadata["question"], known)}, cfg,','            "调用前思考": step["before"], "本次查询": step["queries"]}, cfg,')
base=base.replace('        action = a1["parsed"] or {}','''        action, discarded = normalize_action(a1["parsed"] or {}, metadata["question"], ids, known)
        a1["discarded_restrictions"] = discarded
        a1["normalized"] = action''')
base=base.replace('"下一轮思考": step["after"] or step["after_marker"]}', '''"下一轮思考": step["after"] or step["after_marker"],
                    "另一套抽取记录给出的此刻的主要候选": step["candidate_after"] or "无"}''')
start=base.index('        b2 = checked(folder, "B2"')
end=base.index('        reaction = ',start)
base=base[:start]+'''        b2 = checked_b2(folder, prompts["B2"], b2_input, cfg, ids,
                        {r["id"] for r in step["after"] + step["final_sentences"]},
                        {r["key"] for r in evidence}, set(journal) - adopted, send)
'''+base[end:]
base=base.replace('"answer_chain": reaction.get("answer_chain"), "assertions": reaction.get("assertions", [])}',
                  '"answer_chain": reaction.get("answer_chain"), "assertions": reaction.get("assertions", []),\n               "unjudged_evidence": b2["unjudged_evidence"]}')
base=base.replace('"# v11 小批量运行记录", "", "| 调用 | 通过 | 重试 | 截断 |",\n              "|---|---:|---:|---:|"]',
                  '"# v11.1 小批量运行记录", "", "| 调用 | 通过 | 重试 | 截断 | 未判 |",\n              "|---|---:|---:|---:|---:|"]')
base=base.replace('        counts[phase] = {"passed": passed, "total": len(calls), "retries": retries, "truncated": truncated}\n        report.append(f"| {phase} | {passed}/{len(calls)} | {retries} | {truncated} |")',
'''        counts[phase] = {"passed": passed, "total": len(calls), "retries": retries, "truncated": truncated,
                         "unjudged": len(calls) - passed}
        report.append(f"| {phase} | {passed}/{len(calls)} | {retries} | {truncated} | {len(calls) - passed} |")''')
base=base.replace('    report += ["", f"运行墙钟耗时 {elapsed:.2f} 秒。", "",',
'''    steps = [row for rows in runs.values() for row in rows]
    rejected = sum(len(r["calls"]["A1"]["discarded_restrictions"]) for r in steps)
    normalized = sum(r["calls"]["B2"]["normalized_fields"] for r in steps)
    unjudged_evidence = sum(len(r["calls"]["B2"]["unjudged_evidence"]) for r in steps)
    report += ["", f"A1 丢弃限定 {rejected} 条。B2 归一字段 {normalized} 个（含重试回执）。",
               f"B2 未判证据 {unjudged_evidence} 条。", "",''')
base=base.replace('return {"counts": counts, "agreement": agreement, "aggregate": total, "seconds": round(elapsed, 2)}',
'''return {"counts": counts, "agreement": agreement, "aggregate": total, "seconds": round(elapsed, 2),
            "discarded_restrictions": rejected, "normalized_b2_fields": normalized,
            "unjudged_evidence": unjudged_evidence}''')
assert "query_only_words" not in base and "checked_b2(folder" in base and "candidate_after" in base
Path("v111_runner.py").write_text(base, encoding="utf-8",newline="\n")
