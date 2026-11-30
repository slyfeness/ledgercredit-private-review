import unittest
from v121_filters import select_for_targets, ground_answer


class V121Test(unittest.TestCase):
    def setUp(self):
        self.docs=[{"docid":"1","title":None,"sentences":[{"id":f"1-{i}","text":"line"} for i in range(72)]}]
        self.conditions=[{"id":"A","text":"the identity of a researcher"}]

    def test_unknown_mixed_or_missing_targets_keep_all_new_sentences(self):
        for names in ([],["未知"],["Ada","未知"]):
            result,info=select_for_targets(self.docs,names,[],self.conditions)
            self.assertEqual(result,self.docs)
            self.assertEqual(info[0]["mode"],"unknown_unfiltered")
            self.assertEqual(info[0]["discarded_ids"],[])

    def test_named_target_still_uses_v12_caps_and_null_title(self):
        docs=[{"docid":"1","title":"Ada Lovelace","sentences":self.docs[0]["sentences"]}]+self.docs
        result,_=select_for_targets(docs,["Ada Lovelace"],[],self.conditions)
        self.assertEqual([len(x["sentences"]) for x in result],[60,0])

    def test_grounding_requires_bounded_name_match(self):
        self.assertIsNotNone(ground_answer("Ada Lovelace",{"thought":["I confirm ADA-LOVELACE."],"query":[],"evidence":[]}))
        self.assertIsNone(ground_answer("Ann",{"thought":["Anna had arrived."],"query":[],"evidence":[]}))
        self.assertEqual(ground_answer("Ada Lovelace",{"thought":[],"query":[],"evidence":["Ada Lovelace visited."]}),"evidence")

    def test_grounding_handles_cjk_names_in_unsegmented_text(self):
        self.assertEqual(ground_answer("欧阳修",{"thought":["我正在核实欧阳修的履历。"],"query":[],"evidence":[]}),"thought")
