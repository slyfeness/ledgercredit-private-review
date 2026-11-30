import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from run_chain import run, direct_request, quote_check

class Chain(unittest.TestCase):
    def fixture(self):
        return {"question":"What was checked?","assertions":[{"id":"k1","text":"fixture condition"}],
                "formal_answer":"Observed submission", "trajectory_id":"fixture",
                "steps":[{"facts":{"stage":i,"query":str(i),"new_documents":5,"old_documents":0,
                                   "first_supported":[],"returned":[]},
                          "thinking_before":f"Think {i}", "next_thinking":f"Evidence {i}",
                          **({"formal_answer":"Observed submission"} if i==2 else {})}
                         for i in (1,2)]}
    def test_sequential_prefix_and_retry_only_for_bad_json(self):
        sent=[]
        def request(port,body):
            payload=json.loads(body["messages"][1]["content"])
            sent.append(payload)
            if len(sent)==1:
                content="{bad"
            elif len(sent) in (2,3):
                content=json.dumps({"intent":"description","new_info":"none","reaction":"read",
                                   "reaction_quote":"absent","label":"PRIVATE_A_LABEL","same_as":[9],"reason":"A_ONLY"})
            else:
                content="{}"
            return 200,json.dumps({"choices":[{"message":{"content":content,"reasoning":"FULL"}}]})
        with TemporaryDirectory() as d:
            out=Path(d)
            s,audits=run(self.fixture(),out,123,request)
            self.assertEqual(s["retries"],1)
            self.assertEqual(sent[0],sent[1])
            self.assertNotIn("formal_answer",sent[0]["current"])
            self.assertEqual(sent[2]["ledger_before"][0]["stage"],1)
            self.assertEqual(sent[2]["current"]["formal_answer"],"Observed submission")
            self.assertNotIn("PRIVATE_A_LABEL",json.dumps(sent[-1]))
            self.assertNotIn("A_ONLY",json.dumps(sent[-1]))
            self.assertEqual(len(audits),2)
            self.assertFalse(audits[0]["exact_match"])
            rec=[json.loads(r) for r in (out/"RAW_JUDGE.jsonl").read_bytes().splitlines()]
            self.assertEqual(rec[0]["reasoning_full"],"FULL")

    def test_valid_json_other_shape_is_kept_and_http_failure_is_not_retried(self):
        def request(port,body):
            payload=json.loads(body["messages"][1]["content"])
            if payload.get("current",{}).get("stage")==1:
                return 500,"service failure"
            return 200,'{"choices":[{"message":{"content":"[]"}}]}'
        with TemporaryDirectory() as d:
            out=Path(d)
            s,_=run(self.fixture(),out,123,request)
            self.assertEqual(s["retries"],0)
            self.assertEqual(s["transport_failures"],1)
            a=[json.loads(r) for r in (out/"LEDGER_A.jsonl").read_bytes().splitlines()]
            self.assertEqual(a[1]["output"],[])
    def test_quotes_are_literal_and_do_not_drive_retries(self):
        self.assertTrue(quote_check({"reaction_quote":"word here"},"A word here.")["exact_match"])
        self.assertFalse(quote_check({"reaction_quote":"WORD HERE"},"A word here.")["exact_match"])

if __name__=="__main__":
    unittest.main()

