from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect_v142 import payloads, request_arm


class Client:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def complete(self, wire):
        self.requests.append(wire)
        finish, parsed = next(self.responses)
        return {"request": wire, "finish_reason": finish, "parsed": parsed, "error": None, "elapsed_seconds": 0.1}


class CollectionTest(unittest.TestCase):
    def test_split_arms_do_not_see_excluded_fields(self):
        q1 = {"题目原文": "question", "条件清单": [], "调用前思考": [{"text": "before"}], "本次查询": ["query"]}
        q3 = {"下一轮思考": [{"text": "after"}], "正式答案": [{"text": "source model reply"}]}
        arm = payloads(q1, q3, [{"key": "E5", "about": "Jane", "fact": "born", "conditions": [],
                                "strength": "直接", "text": "do not send this separately"}])
        self.assertEqual(set(arm["T3a"]), {"条件清单", "查询前的思考", "事实清单", "读完返回后的思考", "正式答案"})
        self.assertEqual(set(arm["T3b"]), {"题目原文", "条件清单", "事实清单", "读完返回后的思考", "正式答案"})
        self.assertEqual(set(arm["P2"]), {"题目原文", "查询前的思考", "本次查询"})
        self.assertEqual(arm["T1"]["事实清单"], [{"id": "E5", "about": "Jane", "fact": "born",
                                                   "conditions": [], "strength": "直接"}])

    def test_truncation_reuses_identical_wire_but_bad_json_shape_is_terminal(self):
        client = Client([("length", None), ("stop", {"premises": None})])
        with TemporaryDirectory() as temp:
            path = Path(temp) / "receipt.json"
            result = request_arm(path, "P1", 1, "prompt", {}, client)
            self.assertEqual(client.requests[0], client.requests[1])
            self.assertEqual(len(client.requests), 2)
            self.assertFalse(result["passed"])
            self.assertEqual(result["parsed"], {"premises": None})
            self.assertEqual(request_arm(path, "P1", 1, "prompt", {}, Client([])), result)


if __name__ == "__main__":
    unittest.main()
