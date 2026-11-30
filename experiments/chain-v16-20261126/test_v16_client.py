import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect_v16 import GOLD_FIELD, Recorder, validate


class Client:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def complete(self, wire):
        self.requests.append(wire)
        finish, parsed = next(self.replies)
        return dict(request=wire, finish_reason=finish, parsed=parsed, error=None,
                    elapsed_seconds=0.1, output_tokens=42, raw_response="raw")


class AdapterTest(unittest.TestCase):
    def test_gold_only_goes_to_dg(self):
        with TemporaryDirectory() as folder:
            client = Client([("stop", {"facts": []})])
            log = Recorder(Path(folder), "DG", "fixture answer", client, lambda *args: None)
            with self.assertRaises(AssertionError):
                log("C", "prompt", {GOLD_FIELD: "fixture answer"})
            self.assertEqual(client.requests, [])
            self.assertEqual(log("DG", "prompt", {GOLD_FIELD: "fixture answer"}), {"facts": []})
            wire = client.requests[0]
            self.assertEqual(wire["messages"][1]["content"], json.dumps({GOLD_FIELD: "fixture answer"}, ensure_ascii=False))

    def test_retry_only_on_truncation_and_replay_existing_receipts(self):
        body = {"文档": {"doc": "1", "原文": "example"}}
        with TemporaryDirectory() as folder:
            client = Client([("length", None), ("stop", {"facts": 1})])
            log = Recorder(Path(folder), "D", None, client, lambda *args: None)
            self.assertIsNone(log("D", "prompt", body))
            self.assertEqual(client.requests[0], client.requests[1])
            self.assertEqual(log.rows[0]["receipts"][-1]["parsed"], {"facts": 1})
            self.assertTrue(log.rows[0]["retried"])
            replay = Recorder(Path(folder), "D", None, Client([]), lambda *args: None)
            self.assertIsNone(replay("D", "prompt", body))
            self.assertEqual(replay.rows, log.rows)

    def test_c_keeps_unknown_turn_type_for_ledger_to_count_and_accepts_optional_handling(self):
        decision = dict(type="other", object="object", condition=None, said_in="N1", quote="quote",
                        basis="无", facts=[], reason="")
        self.assertTrue(validate("C", {"changes": [decision], "bet": None}))
        self.assertFalse(validate("C", {"changes": [decision | {"facts": [{}]}], "bet": None}))

    def test_q_accepts_no_quote_when_model_did_not_say_anything(self):
        decision = {"bet": None, "answers": [{"qid": "q1", "said": False}],
                    "memory_claims": [], "self_conflicts": []}
        self.assertTrue(validate("Q", decision))
        self.assertFalse(validate("Q", decision | {"self_conflicts": [{"quote": True}]}))


if __name__ == "__main__":
    unittest.main()
