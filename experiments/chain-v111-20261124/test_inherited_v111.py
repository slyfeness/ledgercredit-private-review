import tempfile
import unittest
from v111_runner import normalize_b2
from pathlib import Path
from v111_runner import checked, materialize, validate, prepare_returns, execute


class RunnerTests(unittest.TestCase):
    def test_retry_carries_actual_validation_error_and_stops_at_three(self):
        payloads = []
        def send(folder, key, prompt, body, cfg, max_retries):
            payloads.append(body)
            return {}, None, [{"request": body, "finish_reason": "stop"}]
        result = checked(Path("."), "A1", "", {"input": "x"}, {}, lambda x: ["bad reference"], send)
        self.assertEqual(len(payloads), 3)
        self.assertEqual(payloads[1]["上一次校验错误"], ["bad reference"])
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["attempts"]), 3)

    def test_reject_invalid_conditions_or_refs(self):
        fact = {"fact":"one", "about":"x", "conditions":[{"id":"c2","effect":"支持"}], "strength":"直接", "ids":["d1"]}
        self.assertTrue(validate("A2", {"facts":[fact]}, {"c1"}, {"d1"}))
        fact["conditions"][0]["id"]="c1"
        self.assertFalse(validate("A2", {"facts":[fact]}, {"c1"}, {"d1"}))
        self.assertTrue(validate("A2", {"facts":[fact]}, {"c1"}, set()))

    def test_b2_deduplicates_verdicts(self):
        value = {"evidence":[{"id":"E1@1","ids":[],"verdict":"没理会","reason":""}],
                 "earlier_adopted":[], "excluded":[], "answer_chain":None, "assertions":[]}
        value["evidence"] *= 2
        clean,changes=normalize_b2(value,{"A"},set(),{"E1@1"},set())
        self.assertEqual(len(clean["evidence"]),1)
        self.assertTrue(any(c["path"].endswith(".duplicate") for c in changes))

    def test_frozen_citations_become_program_keys_and_text(self):
        docs={"1-1":{"docid":"1","text":"Fact one."}}
        value={"facts":[{"fact":"one","about":"x","ids":["1-1"],"conditions":[],"strength":"直接"}]}
        self.assertEqual(materialize(value, docs, 3)[0],
                         {"key":"E1@3","doc":"1","sents":["1-1"],"text":"Fact one.",
                          "fact":"one","about":"x","conditions":[],"strength":"直接"})

    def test_old_text_visible_only_offline(self):
        doc={"docid":"1","title":"Sample","sentences":[{"id":"1-1","text":"Ada wrote it."}]}
        old={"docid":"1","title":"Sample","previous_seen_rings":[1]}
        steps=[{"step":1,"returns":[{"returned":[doc],"fed_to_model":True}],"document_sentences":{"1-1":{"docid":"1","text":"Ada wrote it."}}},
               {"step":2,"returns":[{"returned":[old],"fed_to_model":True}],"document_sentences":{}},
               {"step":3,"returns":[{"returned":[old],"fed_to_model":False}],"document_sentences":{}}]
        rows, texts=prepare_returns(steps)
        self.assertEqual(texts,{1:"Ada wrote it.",2:"Ada wrote it.",3:""})
        self.assertEqual(rows[2]["之前见过"],["Sample"])
        self.assertEqual(rows[2]["新文档"],[])

    def test_synthetic_end_to_end_phase_boundaries_no_gold_and_carry(self):
        step={"step":1,"queries":["Q"],"before":[{"id":"P1","text":"p"}],"after":[{"id":"N1","text":"n"}],
              "returns":[],"document_sentences":{},"new_docs":0,"old_docs":0,"strict":[],
              "after_marker":"","candidate_after":"Ada","final_sentences":[{"id":"F1","text":"actual submission"}]}
        case={"query_id":"toy","group":"C","trajectory_id":"toy__rep1", "conditions":[{"id":"A","text":"answer"}],
              "steps":[step]}
        seen=[]
        def send(folder,key,prompt,body,cfg,max_retries):
            seen.append(body)
            raw=[{"request":body,"finish_reason":"stop"}]
            if key.startswith("A1"):
                return {"targets":[],"plan_ids":[],"plan_match":"思考没说","plan_note":"","looking_for":"x"},None,raw
            if key.startswith("A2"):
                return {"facts":[]},None,raw
            return {},None,raw
        with tempfile.TemporaryDirectory() as root:
            rows, record, _=execute(Path(root),case,{"question":"toy question","gold":"gold-only","t_belief":None},
                                    "a","http://127.0.0.1:1/v1",{k:k for k in ("A1","A2","B2")},send)
        self.assertNotIn("gold-only",str(seen))
        self.assertIn("P1",str(seen[0]))
        self.assertNotIn("P1",str(seen[1]))
        self.assertNotIn("N1",str(seen[0:2]))
        self.assertIn("F1",str(seen[2]))
        self.assertNotIn("查询里题目原文没有的词",seen[0])
        self.assertEqual(seen[2]["另一套抽取记录给出的此刻的主要候选"],"Ada")
        self.assertEqual(rows[0]["未判"],[])
        self.assertIsNone(record["steps"][0]["answer_chain"])


if __name__=="__main__":
    unittest.main()
