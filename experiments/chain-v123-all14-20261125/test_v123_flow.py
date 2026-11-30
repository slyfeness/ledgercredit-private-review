from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import ledger_v123
from v123_runner import execute, PHASES


class V123Test(unittest.TestCase):
    def test_documents_are_full_separate_and_keep_order_after_independent_failures(self):
        docs = [
            {"docid": d, "title": f"title {d}", "sentences":[
                {"id": f"{d}-{i}", "text":"Ada Lovelace appears."} for i in range(1, 6)
            ]}
            for d in ("7","3","9")
        ]
        step = {"step":1,"queries":["Ada Lovelace"],"before":[{"id":"P1","text":"Search Ada Lovelace."}],
                "after":[{"id":"N1","text":"Ada Lovelace appears."}],"after_marker":"",
                "final_sentences":[],"new_docs":3,"old_docs":0,"strict":[],
                "returns":[{"fed_to_model":True,"returned":docs}]}
        case = {"query_id":"toy","trajectory_id":"toy__rep1","group":"W",
                "conditions":[{"id":"A","text":"Which person?"}],"steps":[step]}
        counts, seen = Counter(), []

        def send(folder, key, prompt, body, cfg, max_retries=0):
            phase = key.split(".")[0].split("-")[0]
            seen.append(body)
            if phase == "Q1":
                value = {"targets":[{"object":"Ada Lovelace", "conditions":["A"]}],"restrictions":[]}
            elif phase == "Q2":
                doc, = body["返回句子"]
                self.assertEqual(doc,next(d for d in docs if d["docid"]==doc["docid"]))
                self.assertEqual(body["本步目标"][0]["object"],"Ada Lovelace")
                d = doc["docid"]
                counts[d] += 1
                row = {"about":"Ada Lovelace","condition":"A","effect":"满足","fact":"Ada appears",
                       "ids":[f"{d}-5"],"explicit":"是"}
                bad = {**row,"ids":["7-1"]}
                value = {"facts":"broken"} if d == "3" else {"facts":[row]*4 if d=="7" and counts[d]==1
                         else [bad,row] if d=="9" else [row]}
            elif phase == "Q3":
                self.assertEqual([r["id"] for r in body["事实清单"]],["E1@1","E2@1"])
                value = {"verdicts":{"E1@1":"用了","E2@1":"用了","A":"用了"},"claims":[]}
            else:
                value = {"answer":"Ada Lovelace","dropped":[],"linked":[]}
            return value, None, [{"finish_reason":"stop"}]

        prompts={phase:"{所问对象类型}" if phase=="Q4" else phase for phase in PHASES}
        meta={"question":"Which person?","answer_type":"人名","gold":"Separate Secret","t_belief":None}
        with TemporaryDirectory() as work:
            row,=execute(Path(work),case,meta,"a","http://127.0.0.1:1/v1",prompts,send)
        self.assertEqual(dict(counts),{"7":2,"3":3,"9":1})
        self.assertEqual([c["docid"] for c in row["calls"]["Q2"]],["7","3","9"])
        self.assertEqual(row["unjudged_q2_documents"],["3"])
        self.assertEqual([(ev["key"],ev["doc"]) for ev in row["record"]["evidence"]],
                         [("E1@1","7"),("E2@1","9")])
        self.assertEqual(row["q3_stray_keys"],["A"])
        self.assertNotIn("Separate Secret",str(seen))

    def test_gold_only_in_raw_return_labels_first_sighting(self):
        answer="Alice Delia Example"
        step={"step":1,"targets":[],"evidence":[],"verdicts":{},"excluded":[]}
        record={"conditions":["A"],"steps":[step,{**step,"step":2}]}
        derived=ledger_v123.run(record,{1:"Alice Example was mentioned.",2:"Alice Delia Example was mentioned."},answer)
        self.assertEqual(derived["steps"][0]["missed_gold"],["返回:"+answer])
        self.assertEqual(derived["steps"][1]["missed_gold"],[])
        self.assertFalse(ledger_v123.gold_hit("Example","Alice Example or 42"))
        self.assertFalse(ledger_v123.gold_hit("42","Alice Example or 42"))
