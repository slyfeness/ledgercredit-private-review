from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from v122_runner import execute,PHASES


class FlowTest(unittest.TestCase):
    def test_named_target_full_document_stray_logged_and_gold_kept_local(self):
        sentences=[{"id":f"1-{i}","text":"Ada Lovelace is mentioned."} for i in range(70)]
        prepared={"query_id":"toy","trajectory_id":"toy__rep1","group":"W",
                  "conditions":[{"id":"A","text":"which person?"}],"steps":[
                     {"step":1,"queries":["Ada Lovelace"],"before":[{"id":"P1","text":"Search for Ada Lovelace."}],
                      "after":[{"id":"N1","text":"Ada Lovelace appears."}],"after_marker":"",
                      "final_sentences":[],"new_docs":1,"old_docs":0,"strict":[],
                      "returns":[{"fed_to_model":True,"returned":[{"docid":"1","title":None,"sentences":sentences}]}]}]}
        replies={"Q1":{"targets":[{"object":"Ada Lovelace","conditions":["A"]}],"restrictions":[]},
                 "Q2":{"facts":[{"about":"Ada Lovelace","condition":"A","effect":"满足","fact":"Ada appears",
                                 "ids":["1-69"],"explicit":"是"}]},
                 "Q3":{"verdicts":{"E1@1":"用了","A":"用了"},"claims":[]},
                 "Q4":{"answer":"Ada Lovelace","dropped":[],"linked":[]}}
        observed=[]
        def send(folder,key,prompt,body,cfg,max_retries=0):
            phase=key.split(".")[0]
            observed.append((phase,prompt,body))
            return replies[phase],None,[{"finish_reason":"stop"}]
        with TemporaryDirectory() as path:
            row,=execute(Path(path),prepared,{"question":"which person?","answer_type":"人名","gold":"SECRET_GOLD","t_belief":None},
                         "a","http://127.0.0.1:1/v1",{p:"{所问对象类型}" if p=="Q4" else p for p in PHASES},send)
        self.assertEqual([p for p,*_ in observed],["Q1","Q2","Q3","Q4"])
        self.assertEqual(len(observed[1][2]["返回句子"][0]["sentences"]),70)
        self.assertEqual(row["q3_stray_keys"],["A"])
        self.assertEqual(row["record"]["answer_chain"]["answer"],"Ada Lovelace")
        self.assertNotIn("SECRET_GOLD",str(observed))
