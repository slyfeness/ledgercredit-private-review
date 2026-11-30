from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from v12_runner import execute, PHASES


class V12PipelineTest(unittest.TestCase):
    def test_one_complete_step_wires_phases_q5_and_model_visible_facts(self):
        case={"query_id":"synthetic","trajectory_id":"synthetic__rep1","group":"W",
              "conditions":[{"id":"c1","text":"worked as a mathematician in 1840"},{"id":"A","text":"Which person?"}],
              "steps":[{"step":1,"queries":["Ada Lovelace"],"before":[{"id":"P1","text":"inspect"}],
               "after":[{"id":"N1","text":"evaluate"}],"after_marker":"","final_sentences":[{"id":"F1","text":"Ada Lovelace"}],
               "new_docs":1,"old_docs":0,"strict":[],"returns":[
                   {"fed_to_model":True,"returned":[{"docid":"1","title":"Ada Lovelace","sentences":[
                       {"id":"1-1","text":"Ada Lovelace was a mathematician in 1840."}]}]},
                   {"fed_to_model":False,"returned":[{"docid":"2","title":"Hidden","sentences":[
                       {"id":"2-1","text":"HIDDEN_DATA"}]}]}]}]}
        seen=[]
        replies={"Q1":{"targets":[{"object":"Ada Lovelace","conditions":["c1"]}],"restrictions":[]},
                 "Q2":{"facts":[{"about":"Ada Lovelace","condition":"c1","effect":"满足","fact":"She was a mathematician",
                                  "ids":["1-1"],"explicit":"是"}]},
                 "Q3":{"verdicts":{"E1@1":"用了"},"claims":["Ada Lovelace had 3 cats"]},
                 "Q4":{"answer":"Ada Lovelace","dropped":[{"object":"Grace Hopper","reason":"different period"}],"linked":[]},
                 "Q5-1":{"basis":"条件","basis_conditions":["c1"],"valid":"看不出"}}

        def send(folder,key,prompt,body,config,max_retries=0):
            phase=key.split(".")[0]
            seen.append((phase,prompt,body))
            return replies[phase],None,[{"finish_reason":"stop"}]

        with TemporaryDirectory() as folder:
            rows=execute(Path(folder),case,{"question":"A synthetic question","gold":"GOLD_ONLY","t_belief":None},
                         "a","http://127.0.0.1:42/v1",{q:q+" {上一步答案}" if q=="Q4" else q for q in PHASES},send)
            self.assertTrue((Path(folder)/"results/CHAIN/synthetic__rep1/a.md").is_file())
            self.assertTrue((Path(folder)/"results/STATE/synthetic__rep1/a.jsonl").is_file())
        self.assertEqual([r[0] for r in seen],["Q1","Q2","Q3","Q4","Q5-1"])
        self.assertEqual(seen[3][1],"Q4 无")
        self.assertNotIn("P1",str(seen[1:]))
        self.assertNotIn("HIDDEN_DATA",str(seen))
        self.assertNotIn("GOLD_ONLY",str(seen))
        self.assertEqual(seen[4][2]["证据原句"],[])
        self.assertEqual(rows[0]["record"]["verdicts"]["E1@1"]["verdict"],"采纳")
