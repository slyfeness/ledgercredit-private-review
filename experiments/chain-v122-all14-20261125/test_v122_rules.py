import unittest
from pathlib import Path
from v122_rules import select_all_new, checked_q3


class V122RulesTest(unittest.TestCase):
    def test_q2_keeps_all_sentences_even_for_named_targets_and_empty_title(self):
        docs=[{"docid":"x","title":None,"sentences":[{"id":f"x-{i}","text":"untagged"} for i in range(90)]}]
        selected, log=select_all_new(docs)
        self.assertEqual(selected,docs)
        self.assertEqual(len(log[0]["kept_ids"]),90)
        self.assertEqual(log[0]["discarded_ids"],[])

    def test_q3_records_stray_keys_but_does_not_retry_them(self):
        def send(*args,**kwargs):
            return {"verdicts":{"E1@1":"用了","A":"用了","ghost":False},"claims":[]},None,[{"finish_reason":"stop"}]
        result=checked_q3(Path("."),"prompt",{}, {},{"E1@1"},send)
        self.assertTrue(result["passed"])
        self.assertEqual(result["parsed"]["verdicts"],{"E1@1":"用了"})
        self.assertEqual(result["q3_stray_keys"],["A","ghost"])
        self.assertEqual(len(result["attempts"]),1)

    def test_invalid_known_and_missing_known_still_trigger_retry_and_keep_partial(self):
        responses=[
            {"verdicts":{"E1@1":"用了","E2@1":"maybe","A":"用了"},"claims":[]},
            {"verdicts":{"E2@1":"不信"},"claims":[]},
            {"verdicts":{"E3@1":"没提","c2":"用了"},"claims":[]},
        ]
        payloads=[]
        def send(folder,key,prompt,body,cfg,max_retries=0):
            payloads.append(body)
            return responses[len(payloads)-1],None,[{"finish_reason":"stop"}]
        result=checked_q3(Path("."),"prompt",{}, {},{"E1@1","E2@1","E3@1"},send)
        self.assertTrue(result["passed"])
        self.assertEqual(len(result["attempts"]),3)
        self.assertIn("E2@1",str(payloads[1]))
        self.assertIn("E3@1",str(payloads[2]))
        self.assertNotIn("c2",str(payloads))
        self.assertEqual(result["q3_stray_keys"],["A","c2"])
