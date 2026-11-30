import unittest
from holdout_finalize import finish_ledger


class FinalizeTest(unittest.TestCase):
    def test_normalization_empty_quote_does_not_crash_or_modify_record(self):
        evidence={"key":"E1@1","about":"Ada","text":"---","conditions":[],"fact":"example","strength":"推断"}
        rows={"conditions":["A"],"group":"W","steps":[{"step":1,"evidence":[evidence],
              "verdicts":{"E1@1":{"verdict":"没理会","reason":""}},"targets":[]}]}
        result=finish_ledger(rows,{1:"---"},"Ada",None)
        self.assertEqual(evidence["text"],"---")
        self.assertEqual(result["steps"][0]["missed_gold"],[])

    def test_real_quote_still_marks_missed_gold(self):
        evidence={"key":"E1@1","about":"Ada","text":"Ada visited.","conditions":[],"fact":"example","strength":"直接"}
        rows={"conditions":["A"],"group":"W","steps":[{"step":1,"evidence":[evidence],
              "verdicts":{"E1@1":{"verdict":"没理会","reason":""}},"targets":[]}]}
        self.assertEqual(finish_ledger(rows,{1:"Ada visited."},"Ada",None)["steps"][0]["missed_gold"],["E1@1"])
