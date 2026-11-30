import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect_v151 import client_call, stage_content


class Stub:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def complete(self, request):
        self.requests.append(request)
        finish, parsed = next(self.replies)
        return {"request": request, "finish_reason": finish, "parsed": parsed,
                "error": None, "elapsed_seconds": 0.1, "output_tokens": 12}


class CollectionTest(unittest.TestCase):
    def test_first_step_and_nonrecursive_payloads_keep_original_bytes(self):
        archive = {"step": 1, "user_content": '{ "题目原文": "例子" }'}
        for arm in ("W1", "W2", "W3"):
            self.assertEqual(stage_content(arm, archive, []), archive["user_content"])

    def test_chain_serialization_uses_own_prior_rows_in_order(self):
        archive = {"step": 3, "user_content": '{"前面各步的链":"<<PREV_CHAIN>>","本次查询":["x"]}'}
        rows = [{"step": 1, "passed": True, "parsed": {"intent": "甲", "got": "乙", "turn": "丙", "bet": None}},
                {"step": 2, "passed": False, "parsed": None}]
        expected = ["第 1 步｜想做什么：甲｜拿到什么：乙｜转折：丙｜押：无", "第 2 步｜（未判）"]
        value = stage_content("W3", archive, rows)
        self.assertEqual(value, json.dumps({"前面各步的链": expected, "本次查询": ["x"]}, ensure_ascii=False))
        self.assertEqual(list(json.loads(value)), ["前面各步的链", "本次查询"])

    def test_retry_only_length_and_keep_raw_invalid_result(self):
        client = Stub([("length", None), ("stop", {"intent": 123})])
        original = '{ "题目原文": "例子" }'
        with TemporaryDirectory() as directory:
            path = Path(directory) / "receipt.json"
            row = client_call(path, 1, original, "prompt", client)
            self.assertEqual(len(client.requests), 2)
            self.assertEqual(client.requests[0], client.requests[1])
            self.assertEqual(client.requests[0]["messages"][1]["content"], original)
            self.assertFalse(row["passed"])
            self.assertIsNone(row["parsed"])
            self.assertEqual(row["receipts"][-1]["parsed"], {"intent": 123})
            self.assertTrue(row["retried"])
            self.assertEqual(client_call(path, 1, original, "prompt", Stub([])), row)


if __name__ == "__main__":
    unittest.main()
