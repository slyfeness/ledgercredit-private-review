import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from v13_rules import TruncationGuard, StopRequested, validate_q0, confidence

class V13RulesTest(unittest.TestCase):
    def test_q0_contiguous_and_asked_last(self):
        c = [{"id":"c1","text":"first"},{"id":"c2","text":"second"},{"id":"A","text":"Asked: person"}]
        self.assertEqual(validate_q0({"conditions":c,"answer_type":"a person"}),[])
        self.assertTrue(validate_q0({"conditions":[c[1],c[0],c[2]],"answer_type":"a person"}))
        self.assertTrue(validate_q0({"conditions":c[:-1]+[{"id":"A","text":"person"}],"answer_type":"a person"}))
        self.assertTrue(validate_q0({"conditions":c,"answer_type":"   "}))

    def test_stops_before_another_dispatch_after_overshoot(self):
        with TemporaryDirectory() as path:
            calls=[]
            def fake(folder,key,*args,**kwargs):
                calls.append(key)
                why="length" if len(calls) in (50,51) else "stop"
                return {},None,[{"finish_reason":why}]
            guard=TruncationGuard(Path(path),fake)
            for _ in range(50):
                guard(Path(path),"Q2-1.try1")
            self.assertFalse(guard.triggered)
            guard(Path(path),"Q2-1.try1")
            self.assertEqual(guard.triggered["phase"],"Q2")
            self.assertEqual(guard.triggered["truncated"],2)
            self.assertTrue((Path(path)/"TRUNCATION_STOP.json").exists())
            with self.assertRaises(StopRequested):
                guard(Path(path),"Q1.try1")
            self.assertEqual(len(calls),51)

    def test_disagreement_for_tier_or_answer(self):
        def row(i,tier,answer):
            return {"step":i,"derived":{"tier":tier,"chain":{"answer":answer}}}
        a=[row(1,"x",None),row(2,"x","Ada Lovelace"),row(3,"x","Ada Lovelace")]
        b=[row(1,"x",None),row(2,"y","Ada Lovelace"),row(3,"x","Different Person")]
        self.assertEqual([r["agree"] for r in confidence(a,b)],[True,False,False])
