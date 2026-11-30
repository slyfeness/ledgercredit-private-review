from pathlib import Path
old = Path(r"C:/Users/24413/.codex/chain-v11-20261124")
verify = (old/"verify_v11.py").read_text(encoding="utf-8")
verify = verify.replace("v11_runner","v111_runner").replace(", query_only_words","")
verify = verify.replace('                        if phase == "A1":','''                        if phase != "B2":
                            assert "另一套抽取记录给出的此刻的主要候选" not in payload
                        else:
                            assert payload["另一套抽取记录给出的此刻的主要候选"] == (prepared["candidate_after"] or "无")
                        if phase == "A1":''')
verify = verify.replace('                            assert payload["查询里题目原文没有的词"] == query_only_words(\n                                prepared["queries"], payload["题目原文"], payload["当前状态"]["已出现过的对象"])',
                         '                            assert "查询里题目原文没有的词" not in payload')
verify = verify.replace('                for phase, info in row["calls"].items():',
'''                b2 = row["calls"]["B2"]
                fresh = {ev["key"] for ev in row["record"]["evidence"]}
                judged = set(row["record"]["verdicts"])
                unjudged = set(b2["unjudged_evidence"])
                assert judged | unjudged == fresh and not judged & unjudged
                assert row["record"]["unjudged_evidence"] == b2["unjudged_evidence"]
                for phase, info in row["calls"].items():''')
assert 'assert "查询里题目原文没有的词" not in payload' in verify
Path("verify_v111.py").write_text(verify,encoding="utf-8",newline="\n")
Path("idle_v111.py").write_text((old/"idle_v11.py").read_text(encoding="utf-8").replace("v11_runner","v111_runner"),
                               encoding="utf-8",newline="\n")
test=(old/"test_v11_runner.py").read_text(encoding="utf-8").replace("from v11_runner import","from v111_runner import")
test=test.replace('"after_marker":"","final_sentences"','"after_marker":"","candidate_after":"Ada","final_sentences"')
test=test.replace('self.assertEqual(rows[0]["未判"],["B2"])','self.assertEqual(rows[0]["未判"],[])')
test=test.replace('self.assertIn("F1",str(seen[2]))','''self.assertIn("F1",str(seen[2]))
        self.assertNotIn("查询里题目原文没有的词",seen[0])
        self.assertEqual(seen[2]["另一套抽取记录给出的此刻的主要候选"],"Ada")''')
Path("test_inherited_v111.py").write_text(test,encoding="utf-8",newline="\n")
publish=(old/"publish_v11_private.py").read_text(encoding="utf-8")
publish=publish.replace("chain-v11-20261124","chain-v111-20261124").replace("Archive v11 stepwise","Archive v11.1 stepwise")
Path("publish_v111_private.py").write_text(publish,encoding="utf-8",newline="\n")
