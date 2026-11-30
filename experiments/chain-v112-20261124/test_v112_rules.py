from v112_runner import ledger, normalize_action
import unittest


class TestV112(unittest.TestCase):
    def test_restrictions_keep_numbers_and_drop_legacy_guesses(self):
        reply = {"targets": [{"object": "Unknown", "guesses": [2009], "restrictions": [
            {"condition":"c1", "question_says":"in this decade", "narrowed_to":"2009"},
            {"condition":"c1", "question_says":"in this decade", "narrowed_to":"The Archive (building)"},
            {"condition":"c1", "question_says":"in another decade", "narrowed_to":"2005"},
        ]}]}
        accepted, rejected = normalize_action(reply, "Identify the site in this decade.", {"c1"}, ["Archive"])
        target, = accepted["targets"]
        self.assertNotIn("guesses", target)
        self.assertEqual(target["restriction"], "2009")
        self.assertEqual([r["reason"] for r in rejected], ["matches_known_object", "question_quote_not_found"])
        self.assertEqual(reply["targets"][0]["guesses"], [2009])

    def test_name_matches_after_normalizing_article_parenthetical_and_initial(self):
        self.assertTrue(ledger.same("The Archive (old building)", "Archive"))
        self.assertTrue(ledger.same("Richard C. Larson", "Richard Larson"))

    def test_ledger_keeps_links_and_marks_asked_item_when_answer_has_evidence(self):
        records = {"conditions":["A","c1"], "steps":[
            {"step":1, "answer_chain":{"answer":"The Archive (building)", "linked":[{"object":"River City","conditions":["c1"]}]},
             "verdicts":{"E1@1":"采纳"}, "evidence":[{"key":"E1@1","about":"Archive","strength":"直接",
                       "conditions":[{"id":"c1","effect":"支持"}]}]},
            {"step":2, "answer_chain":{"answer":"Archive","linked":[]}},
            {"step":3, "answer_chain":{"answer":"Museum","linked":[]}},
        ]}
        rows = ledger.run(records)["steps"]
        self.assertEqual(rows[0]["view"]["A"][0], "✔")
        self.assertEqual(rows[1]["chain"]["linked"][0]["object"], "River City")
        self.assertEqual(rows[2]["chain"]["linked"], [])
        self.assertEqual(rows[2]["view"]["A"][0], "○")

    def test_readmission_is_only_marked_as_a_transition(self):
        records = {"conditions":["A"], "steps":[
            {"step":1, "answer_chain":{"answer":"Bea","linked":[]}, "excluded":[{"object":"Ada"}]},
            {"step":2, "answer_chain":{"answer":"Ada","linked":[]}},
            {"step":3, "answer_chain":{"answer":"Ada","linked":[]}},
        ]}
        self.assertEqual(["改正" in r["labels"] for r in ledger.run(records)["steps"]], [False,True,False])
