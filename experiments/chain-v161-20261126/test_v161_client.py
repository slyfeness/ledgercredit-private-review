import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from collect_v161 import Caller, GOLD_FIELD


class Stub:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def complete(self, request):
        self.requests.append(request)
        finish, parsed, error = next(self.responses)
        return {"request": request, "finish_reason": finish, "parsed": parsed, "error": error,
                "elapsed_seconds": 0.1, "output_tokens": 13, "raw_response": "raw"}


class ClientTest(unittest.TestCase):
    def test_any_dict_is_returned_verbatim(self):
        raw = {"object": None, "turn_basis": "", "unknown": True}
        with TemporaryDirectory() as path:
            caller = Caller(Path(path), Stub([("stop", raw, None), ("stop", {}, None)]), lambda *args: None)
            self.assertIs(caller("Q", "prompt", {}), raw)
            self.assertEqual(caller("V", "prompt", {}), {})

    def test_retries_length_once_and_preserves_unjudged_receipt(self):
        with TemporaryDirectory() as path:
            client = Stub([("length", None, "json_parse_failed"), ("length", {"bet": None}, None)])
            caller = Caller(Path(path), client, lambda *args: None)
            self.assertIsNone(caller("Q", "prompt", {}))
            self.assertEqual(client.requests[0], client.requests[1])
            self.assertTrue(caller.rows[0]["retried"])
            self.assertEqual(caller.rows[0]["error"], "output_truncated")
            replay = Caller(Path(path), Stub([]), lambda *args: None)
            self.assertIsNone(replay("Q", "prompt", {}))
            self.assertEqual(replay.rows, caller.rows)

    def test_disallowed_kind_or_designated_gold_is_rejected_before_transport(self):
        with TemporaryDirectory() as path:
            client = Stub([])
            caller = Caller(Path(path), client, lambda *args: None)
            with self.assertRaises(AssertionError):
                caller("DG", "prompt", {})
            with self.assertRaises(AssertionError):
                caller("V", "prompt", {"nested": [{GOLD_FIELD: "private"}]})
            self.assertEqual(client.requests, [])


if __name__ == "__main__":
    unittest.main()
