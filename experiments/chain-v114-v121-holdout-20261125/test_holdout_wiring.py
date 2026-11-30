import tempfile
import unittest
from pathlib import Path
import v121_runner
import v114_runner

def toy():
    return {"query_id":"q","trajectory_id":"q__rep1","group":"C","conditions":[{"id":"A","text":"which archive?"}],"steps":[
        {"step":1,"queries":["archive"],"before":[{"id":"P1","text":"Look up the archive"}],
         "after":[{"id":"N1","text":"The archive name is still unknown."}],"after_marker":"","final_sentences":[],
         "returns":[{"fed_to_model":True,"returned":[{"docid":"1","title":None,"sentences":[{"id":"1-1","text":"Various archives exist."}]}]}],
         "new_docs":1,"old_docs":0,"strict":[],"candidate_after":None}
    ]}

class Wiring(unittest.TestCase):
    def test_v121_sends_type_only_by_q4_template_and_clears_invented_name(self):
        replies={"Q1":{"targets":[{"object":"未知","conditions":["A"]}],"restrictions":[]},
                 "Q2":{"facts":[]},"Q3":{"verdicts":{},"claims":[]},
                 "Q4":{"answer":"Blue Archive","linked":[],"dropped":[]}}
        calls={}
        def send(folder,key,prompt,payload,cfg,max_retries):
            phase=key.split(".")[0]
            calls[phase]=(prompt,payload)
            return replies[phase],None,[{"finish_reason":"stop"}]
        with tempfile.TemporaryDirectory() as d:
            row=v121_runner.execute(Path(d),toy(),{"question":"which archive?","answer_type":"具体档案馆","gold":"GOLD_ONLY","t_belief":None},
                  "a","http://127.0.0.1:1/v1",{p:"{所问对象类型}" if p=="Q4" else p for p in v121_runner.PHASES},send)[0]
        self.assertEqual(calls["Q4"][0],"具体档案馆")
        self.assertIsNone(row["record"]["answer_chain"]["answer"])
        self.assertTrue(row["calls"]["Q4"]["name_check"]["cleared"])
        self.assertEqual(len(calls["Q2"][1]["返回句子"][0]["sentences"]),1)
        self.assertNotIn("GOLD_ONLY",str(calls))

    def test_v114_sends_type_only_in_b2_input(self):
        replies={"A1":{"targets":[],"looking_for":"archive","plan_match":"一致","plan_ids":[],"plan_note":""},
                 "A2":{"facts":[]},"B2":{"answer_chain":{"answer":None,"linked":[]},"evidence":[]}}
        calls={}
        def send(folder,key,prompt,payload,cfg,max_retries):
            phase=key.split(".")[0]
            calls[phase]=payload
            return replies[phase],None,[{"finish_reason":"stop"}]
        with tempfile.TemporaryDirectory() as d:
            v114_runner.execute(Path(d),toy(),{"question":"which archive?","answer_type":"具体档案馆","gold":"GOLD_ONLY","t_belief":None},
                                "a","http://127.0.0.1:1/v1",{p:p for p in v114_runner.PHASES},send)
        self.assertEqual(calls["B2"]["所问对象类型"],"具体档案馆")
        self.assertNotIn("所问对象类型",calls["A1"])
        self.assertNotIn("所问对象类型",calls["A2"])
        self.assertNotIn("GOLD_ONLY",str(calls))
