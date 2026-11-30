from pathlib import Path
prior=Path.cwd().parent/"chain-v122-all14-20261125"
s=(prior/"build_delivery_v122.py").read_text(encoding="utf-8").replace("v12.2", "v12.3").replace("results_v122", "results_v123")
s=s.replace("from ledger_v113 import same","from ledger_v123 import same")
s=s.replace('v12 = root.parent / "chain-v12-20261124"\nv121 = root.parent / "chain-v114-v121-holdout-20261125"',
            'v122 = root.parent / "chain-v122-all14-20261125"')
s=s.replace('phase == "Q5"', 'phase in ("Q2", "Q5")')
s=s.replace('prior_hold = v121 / "v121_frozen"\nprior_old = v12 / "results"',
            'baseline = v122 / "results"')
s=s.replace('checked_tree(prior_hold, read(v121 / "VERIFIED.json")["v121"]["files"])\nchecked_tree(prior_old, read(v12 / "VERIFIED.json")["files"])',
            'checked_tree(baseline, read(v122 / "VERIFIED.json")["files"])')
s=s.replace('all_rows, hold_rows, agreement = [], [], {}','all_rows, agreement = [], {}')
s=s.replace('    old = qid in OLD\n    prior_file = prior_old if old else prior_hold\n','')
s=s.replace('        "baseline": "v12" if old else "v12.1",\n        "baseline_evidence_a": evidence(state(prior_file, qid, "a")),',
'''        "baseline_evidence_a": evidence(state(baseline, qid, "a")),
        "missed_gold": [{"step":r["step"],"sources": sorted({
            "排除" if key.startswith("排除:") else "返回原文" if key.startswith("返回:") else "证据"
            for key in r["missed_gold"]
        })} for r in da if r["missed_gold"]],''')
s=s.replace('    if not old:\n        hold_rows += a + b\n','')
s=s.replace('assert len(all_rows) == 308 and len(hold_rows) == 138','assert len(all_rows) == 308')
s=s.replace('hold_q2 = by_phase(hold_rows)["Q2"]\nprev_q2 = read(v121 / "PAIR_RECEIPT.json")["v121"]["counts"]["Q2"]',
            'assert stats["Q2"]["calls"] == verified["q2_calls"]')
a=s.index('    "| Q2 范围')
b=s.index('    "| 分组',a)
s=s[:a]+'    "Q2 的统计单位为单篇新文档。",\n    "",\n'+s[b:]
s=s.replace('"| 轨迹 | v12.3 a 遍证据 | v12 a 遍证据 | v12.1 a 遍证据 | CHAIN | STATE |",\n    "|---|---:|---:|---:|---|---|",',
'"| 轨迹 | v12.3 a 遍证据 | v12.2 a 遍证据 | 放过正确线索（a 遍） | CHAIN | STATE |",\n    "|---|---:|---:|---|---|---|",')
s=s.replace('    v, h = (e["baseline_evidence_a"], "—") if qid in OLD else ("—", e["baseline_evidence_a"])',
'''    misses = "、".join(f"第 {m['step']} 步（{' / '.join(m['sources'])}）" for m in e["missed_gold"]) or "—"''')
s=s.replace("{v} | {h} | {chain}", "{e['baseline_evidence_a']} | {misses} | {chain}")
s=s.replace('    p = root / "input" / name', '    p = root / name if name=="ANSWER_TYPES_all14.json" else v122 / "input" / name')
assert "v121" not in s and "prior_hold" not in s and "hold_rows" not in s
Path("build_delivery_v123.py").write_bytes(s.encode("utf-8"))
