import unittest

from narr49 import (build_m2, check_m3, cognition_messages, legacy_units,
                    lookup, observation_rows, render_chain)


def fixture():
    return {
        "id": "synthetic",
        "question": "Who met the requirements?",
        "stages": [
            {"n": 1, "pre": "Try Avela first.", "after": "The launch date matters. Try its record.",
             "queries": ["Avela"], "docs": [
                 {"id": "01", "title": "Avela", "text": "Avela launched in 1902. Its owner is unrelated.", "new": True},
                 {"id": "02", "title": "Velnor", "text": "Velnor opened in 1908.", "new": True}]},
            {"n": 2, "pre": "", "after": "", "queries": ["Avela record", "Avela archives"], "docs": [
                 {"id": "01", "title": "Avela", "text": "Avela launched in 1902. Its owner is unrelated.", "new": False, "first_step": 1},
                 {"id": "01@p2", "title": "Avela", "text": "The record dates from 1900.", "new": True}]}
        ],
        "final": {"submitted": False, "text": "budget ended"},
    }


class TestNarr49(unittest.TestCase):
    def test_one_segment_per_unit_and_shared_parallel_calls(self):
        units = legacy_units(fixture(), "budget")
        self.assertEqual([u["id"] for u in units], ["S1", "S2"])
        self.assertEqual(units[1]["text"], "The launch date matters. Try its record.")
        self.assertEqual([q["id"] for q in units[1]["queries"]], ["S2/Q1", "S2/Q2"])
        self.assertEqual(units[1]["visible_through"], 1)
        self.assertFalse(units[1]["subcall_return_mapping_verified"])

    def test_final_and_partial_are_distinct(self):
        trace = fixture()
        trace["stages"][-1]["after"] = "I keep trying."
        self.assertEqual(legacy_units(trace, "budget")[-1]["kind"], "partial")
        trace["final"] = {"submitted": True, "text": "Avela."}
        final = legacy_units(trace, "submitted")[-1]
        self.assertEqual((final["id"], final["text"], final["answer"]), ("F", "I keep trying.", "Avela."))

    def test_conflicting_duplicate_archival_views_stop(self):
        trace = fixture()
        trace["stages"][1]["pre"] = "A different generation"
        with self.assertRaises(ValueError):
            legacy_units(trace, "budget")

    def test_cognition_input_has_no_other_generation_or_observation(self):
        trace = fixture()
        msg = cognition_messages("isolated", trace["question"], {"needs": []}, legacy_units(trace, "budget")[1])
        self.assertIn("Try its record.", msg[1]["content"])
        self.assertIn("Avela archives", msg[1]["content"])
        self.assertNotIn("Try Avela first.", msg[1]["content"])
        self.assertNotIn("1902", msg[1]["content"])

    def test_observation_index_does_not_replay_an_omitted_original(self):
        rows = observation_rows(fixture())
        self.assertEqual([r["status"] for r in rows[2]["firings"]], ["repeat_omitted", "old_doc_new_fragment"])
        self.assertEqual(rows[2]["firings"][0]["text"], "")
        self.assertEqual(rows[2]["firings"][0]["repeat_of"], "S1/D1")
        self.assertEqual(rows[2]["firings"][1]["text"], "The record dates from 1900.")

    def test_prefix_invariance_and_excerpt_level_associations(self):
        trace = fixture()
        obs = observation_rows(trace)
        j = {"text": "Avela launched in 1902.", "object": "Avela", "source_hint": ""}
        ev = [
            {"id": "E1", "fragment": "S1/D1", "citations": [{"start": 0, "end": 23}], "valid": True},
            {"id": "E2", "fragment": "S1/D1", "citations": [{"start": 24, "end": 47}], "valid": True}]
        prefix = lookup(j, 1, {1: obs[1]}, ev)
        self.assertEqual(lookup(j, 1, obs, ev), prefix)
        self.assertEqual(prefix["hits"][0]["evidence_ids"], ["E1"])
        self.assertFalse(prefix["verified"])

    def test_shared_records_repair_and_mark_missing(self):
        trace = fixture()
        needs = {"needs": [{"id": "C1", "text": "launch"}]}
        evidence = {1: [{"doc": "02", "needs": [1], "object": "Avela", "note": "launch",
                         "quotes": ["Avela launched in 1902."]}]}
        extractions = {"S2": {
            "narrative": {"text": "A date mattered.", "quotes": ["The launch date matters."]},
            "judgments": [{"text": "Date matters", "object": "Avela", "needs": ["C1"],
                           "quotes": ["The launch date matters."], "source_hint": "invented title"}],
            "plan": {"why": "launch date", "text": "try record", "needs": ["C1"], "quotes": ["Try its record."]},
            "targets": [], "final_judgments": []}}
        ledger = build_m2(trace, needs, "budget", evidence, extractions)
        self.assertEqual(ledger["evidence"][0]["doc"], "01")
        self.assertEqual(ledger["evidence"][0]["doc_as_reported"], "02")
        self.assertEqual(ledger["evidence"][0]["needs"], ["C1"])
        self.assertEqual(ledger["units"]["S2"]["judgments"][0]["source_hint"]["status"], "not_literal")
        self.assertEqual(ledger["requirements"]["C1"]["judgment_ids"], ["S2/J1"])
        self.assertEqual(ledger["presentation"][0]["understanding_unit"], "S2")
        self.assertEqual(ledger["presentation"][1]["planning_unit"], "S2")
        self.assertEqual(ledger["presentation"][1]["evidence_status"], "extraction_missing")
        self.assertIn("没有后续处理机会", render_chain(ledger))

    def test_m3_rejects_future_evidence_and_unattributable_waste(self):
        trace = fixture()
        trace["stages"][-1]["after"] = "I am repeating this."
        needs = {"needs": [{"id": "C1", "text": "launch"}]}
        ledger = build_m2(trace, needs, "budget", {2: [
            {"doc": "01@p2", "quotes": ["The record dates from 1900."], "object": "Avela", "needs": ["C1"], "note": "date"}]}, {})
        output = {"events": [
            {"type": "P", "mode": "confirm", "stage": "S1", "needs": ["C1"], "evidence_ids": ["S2/E1"],
             "judgment_ids": [], "action_ids": [], "verdict": "成立", "quotes": []},
            {"type": "W", "stage": "S1", "needs": [], "evidence_ids": [], "judgment_ids": [],
             "action_ids": ["S2/Q2"], "verdict": "成立", "quotes": []}],
            "states": []}
        result = check_m3(ledger, output)
        self.assertIn("future_evidence", result["events"][0]["issues"])
        self.assertIn("action_stage_mismatch", result["events"][1]["issues"])


if __name__ == "__main__":
    unittest.main()
