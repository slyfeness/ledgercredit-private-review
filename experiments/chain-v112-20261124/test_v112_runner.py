import unittest
from pathlib import Path
from v112_runner import normalize_action, normalize_b2, checked_b2, ledger


class TestV112Inherited(unittest.TestCase):
    def test_restrictions_ignore_punctuation_and_names_drop_without_global_error(self):
        out, discarded = normalize_action(
            {"targets":[{"guesses":[2009],
                         "restrictions":[
                             {"condition":"c1","question_says":"a medical professional","narrowed_to":"doctor"},
                             {"condition":"c1","question_says":"medical professional","narrowed_to":"Richard C. Larson"},
                             {"condition":"c1","question_says":"only in 2000","narrowed_to":"2002"},
                             {"condition":"c9","question_says":"medical professional","narrowed_to":"surgeon"}]}]},
            "Find a MEDICAL-professional.", {"c1"}, ["Richard Larson"])
        self.assertNotIn("guesses",out["targets"][0])
        self.assertEqual(out["targets"][0]["restriction"],"doctor")
        self.assertEqual(len(discarded),3)
        self.assertTrue(ledger.same("Richard C. Larson","Richard Larson"))

    def test_b2_specific_keywords_and_citation_cleanup(self):
        result, changes=normalize_b2({
            "evidence":[{"id":"E1@1","verdict":"采纳","ids":["N1","N9"]}],
            "earlier_adopted":[{"id":"E4@9","ids":["N1"]}],
            "excluded":[{"object":"Ada","reason":"x","basis":"条件 c1 和 c99","basis_conditions":[],
                         "valid":"推断不成立。","ids":["N1","P1"]}],
            "answer_chain":{"answer":"Ada","linked":[{"object":"Org","conditions":["c1","c5"]}]},
            "assertions":[{"claim":"x","conditions":["A","c9"],"tokens":["1920"],"ids":["F1","N1"]}]
        }, {"c1","A"},{"N1"},{"E1@1"},set())
        self.assertEqual(result["excluded"][0],{"object":"Ada","reason":"x","basis":"条件","basis_conditions":["c1"],"valid":"不成立","ids":["N1"]})
        self.assertEqual(result["evidence"][0]["ids"],["N1"])
        self.assertEqual(result["earlier_adopted"],[])
        self.assertEqual(result["answer_chain"]["linked"][0]["conditions"],["c1"])
        self.assertEqual(result["assertions"][0]["conditions"],["A"])
        self.assertTrue(changes)

    def test_exhausted_retries_keep_valid_partial_and_mark_real_missing(self):
        responses=iter([
            ({"evidence":[{"id":"E1@2","verdict":"采纳","ids":[]}],
              "answer_chain":{"answer":"Ada","linked":[]}},None),
            (None,"json_invalid"),
            ({"evidence":[{"id":"E2@2","verdict":"没理会","ids":[]}],
              "answer_chain":{"answer":9,"linked":[]}},None),
        ])
        def send(*args,**kwargs):
            parsed,error=next(responses)
            return parsed,error,[{"finish_reason":"stop"}]
        row=checked_b2(Path("."),"",{}, {},{"c1"},set(),{"E1@2","E2@2","E3@2"},set(),send)
        self.assertFalse(row["passed"])
        self.assertEqual(row["unjudged_evidence"],["E3@2"])
        self.assertEqual([x["verdict"] for x in row["parsed"]["evidence"]],["采纳","没理会"])
        self.assertIsNone(row["parsed"]["answer_chain"])
        self.assertEqual(len(row["attempts"]),3)

    def test_parseable_and_no_missing_verdict_does_not_retry(self):
        def send(*args,**kwargs):
            return {"excluded": "broken", "answer_chain": {"answer": 1}},None,[{"finish_reason":"stop"}]
        row=checked_b2(Path("."),"",{}, {},{"c1"},set(),set(),set(),send)
        self.assertEqual(len(row["attempts"]),1)
        self.assertTrue(row["passed"])
        self.assertIsNone(row["parsed"]["answer_chain"])
