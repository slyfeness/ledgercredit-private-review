import unittest
from pathlib import Path
from v131_rules import prior_candidates, validate_q0
from v131_checked import checked


class V131RulesTest(unittest.TestCase):
    def test_only_previous_candidate_records_in_first_seen_order(self):
        rows=[{"targets":[{"object":"Ada Lovelace"},{"object":"未知"}],
               "answer_chain":{"answer":"Ada Lovelace","linked":[{"object":"Charles Babbage"}]},
               "excluded":[{"object":"Grace Hopper"}],"evidence":[{"about":"Never Include"}]},
              {"targets":[{"object":"The Ada Lovelace"}],
               "answer_chain":{"answer":None,"linked":[]},"excluded":[]}]
        self.assertEqual(prior_candidates(rows),["Ada Lovelace","Charles Babbage","Grace Hopper"])

    def test_candidate_cap_and_q0_cap(self):
        rows=[{"targets":[{"object":f"Candidate{i:02d}"} for i in range(40)]}]
        self.assertEqual(prior_candidates(rows),[f"Candidate{i:02d}" for i in range(30)])
        def answer(n):
            return {"conditions":[{"id":f"c{i}","text":"The composer performs"} for i in range(1,n+1)]
                         +[{"id":"A","text":"Asked: the composition"}],"answer_type":"作品"}
        self.assertEqual(validate_q0(answer(10)),[])
        self.assertTrue(validate_q0(answer(11)))

    def test_retry_is_identical_and_second_length_is_terminal(self):
        seen=[]
        def send(folder,key,prompt,body,cfg,max_retries):
            seen.append((prompt,body,cfg))
            return {},None,[{"finish_reason":"length","parsed":{}}]
        call=checked(Path("."),"Q4","prompt",{"question":"test"},{"reasoning_effort":"medium"},lambda value:[],send)
        self.assertFalse(call["passed"])
        self.assertIsNone(call["parsed"])
        self.assertEqual(len(seen),2)
        self.assertEqual(seen[0],seen[1])
        self.assertEqual([a["truncation_retry"] for a in call["attempts"]],[False,True])
