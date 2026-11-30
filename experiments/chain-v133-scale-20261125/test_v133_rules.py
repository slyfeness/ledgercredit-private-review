import unittest

import v133_rules as rules


class VoteTest(unittest.TestCase):
    def test_two_extra_votes_supply_restriction_but_not_target(self):
        calls = [
            {"parsed": {"targets": [{"object": "Original", "conditions": ["c1"]}],
                        "restrictions": [{"words": "opening date", "question_phrase": "opening date"}]}},
            {"parsed": {"targets": [{"object": "Alternate", "conditions": []}],
                        "restrictions": [{"words": "winter", "question_phrase": "opening date"}]}},
            {"parsed": {"targets": [], "restrictions": [{"words": "Saturday", "question_phrase": "opening date"}]}},
        ]
        targets, votes = rules.combine_votes(calls, "What is the opening date?", ())
        self.assertEqual(targets, [{"object": "Original", "conditions": ["c1"], "restriction": "winter"}])
        self.assertEqual([b["yes"] for b in votes["ballots"]], [False, True, True])
        self.assertTrue(votes["changed_from_primary"])

    def test_one_vote_does_not_pass_majority(self):
        calls = [{"parsed": {"targets": [{"object": "Original", "conditions": []}],
                             "restrictions": [{"words": "winter", "question_phrase": "opening date"}]}},
                 {"parsed": {}}, {"parsed": None}]
        targets, votes = rules.combine_votes(calls, "What is the opening date?", ())
        self.assertEqual(targets[0]["restriction"], "")
        self.assertEqual(votes["yes_count"], 1)
        self.assertTrue(votes["changed_from_primary"])


class FactTest(unittest.TestCase):
    @staticmethod
    def fact(about, **extra):
        return {"about": about, "condition": "c1", "effect": "满足", "fact": "Fact",
                "ids": ["100-1"], "explicit": "是", **extra}

    def test_missing_key_causes_format_retry_even_for_target(self):
        self.assertTrue(rules.check_document_facts({"facts": [self.fact("Candidate")] }))
        self.assertFalse(rules.check_document_facts({"facts": [self.fact("Candidate", key="")] }))

    def test_blank_key_only_kept_for_named_matches(self):
        raw = {"facts": [self.fact("Unrelated", key=" "), self.fact("Alice B. Example", key=""),
                         self.fact("New", key="concrete feature")]}
        kept, invalid, dropped = rules.filter_facts(raw, {"c1"}, {"100-1"},
                                                    ["Alice Example"])
        self.assertEqual(invalid, [])
        self.assertEqual([f["about"] for f in kept], ["Alice B. Example", "New"])
        self.assertEqual([f["about"] for f in dropped], ["Unrelated"])

    def test_project_evidence_id_for_frozen_ledger(self):
        record = {"steps": [{"evidence": [{"evidence_id": "E1@1", "key": "specific feature"}]}]}
        projected = rules.ledger_record(record)
        self.assertEqual(projected["steps"][0]["evidence"][0]["key"], "E1@1")
        self.assertEqual(record["steps"][0]["evidence"][0]["key"], "specific feature")


if __name__ == "__main__":
    unittest.main()
