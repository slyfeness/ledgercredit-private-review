from pathlib import Path
import unittest

from v13_checked import checked, checked_q3


class TestMediumFallback(unittest.TestCase):
    def run_with(self, replies, fn=checked):
        recorded=[]
        def send(folder,key,prompt,body,cfg,max_retries):
            effort=cfg["reasoning_effort"]
            recorded.append((prompt,body,effort,max_retries))
            value,finish,error=replies[len(recorded)-1]
            return value,error,[{"parsed":value,"finish_reason":finish,"error":error}]
        args=(Path("."),"Q2","frozen prompt",{"x":123},{"reasoning_effort":"high"})
        if fn is checked_q3:
            call=fn(args[0],*args[2:],{"E1@1","E2@1"},send)
        else:
            call=fn(*args,lambda v: [] if v=={"ok":True} else ["need ok"],send)
        return call, recorded

    def test_high_length_even_parseable_uses_same_payload_medium_once(self):
        result,trace=self.run_with([({"ok":True},"length",None), ({"ok":True},"stop",None)])
        self.assertTrue(result["passed"])
        self.assertTrue(result["fallback_medium"])
        self.assertEqual([r[2] for r in trace],["high","medium"])
        self.assertEqual(trace[0][:2],trace[1][:2])
        self.assertEqual([r["fallback_medium"] for r in result["attempts"]],[False,True])

    def test_medium_length_is_terminal_unjudged(self):
        result,trace=self.run_with([(None,"length","json_parse_failed"), ({"ok":True},"length",None)])
        self.assertFalse(result["passed"])
        self.assertIsNone(result["parsed"])
        self.assertEqual(len(trace),2)

    def test_malformed_medium_respects_existing_validation_retry(self):
        result,trace=self.run_with([(None,"length","json_parse_failed"), (None,"stop","json_parse_failed"),
                                    ({"ok":True},"stop",None)])
        self.assertTrue(result["passed"])
        self.assertEqual([r[2] for r in trace],["high","medium","high"])
        self.assertIn("上一次校验错误",trace[2][1])

    def test_q3_keeps_valid_partial_when_later_high_and_medium_truncate(self):
        result,trace=self.run_with([
            ({"verdicts":{"E1@1":"用了","A":"不信"},"claims":[]},"stop",None),
            ({"verdicts":{"E2@1":"用了"},"claims":[]},"length",None),
            ({"verdicts":{"E2@1":"用了"},"claims":[]},"length",None),
        ],checked_q3)
        self.assertFalse(result["passed"])
        self.assertEqual(result["parsed"]["verdicts"],{"E1@1":"用了"})
        self.assertEqual(result["unjudged_evidence"],["E2@1"])
        self.assertEqual(result["q3_stray_keys"],["A"])
        self.assertEqual(trace[1][:2],trace[2][:2])
