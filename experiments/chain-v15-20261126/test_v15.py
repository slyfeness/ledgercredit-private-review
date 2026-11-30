from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect_v15 import chain_text, reader_body, writer_body, invoke, step_checks


class Stub:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def complete(self, request):
        self.requests.append(request)
        finish, parsed = next(self.replies)
        return dict(request=request, finish_reason=finish, parsed=parsed, error=None, elapsed_seconds=0.2)


class CollectionTest(unittest.TestCase):
    def test_writer_includes_doc_id_and_terminal_policy_reply_unchanged(self):
        q1 = {"题目原文": "q", "条件清单": [], "调用前思考": [], "本次查询": ["lookup"]}
        q3 = {"下一轮思考": [], "正式答案": [{"id": "F1", "text": "提交的回答"}], "下一次查询": ["exclude"]}
        facts = [{"key": "E1", "doc": "321", "about": "candidate", "fact": "f",
                  "conditions": [{"condition": "A", "effect": "支持"}], "strength": "直接", "text": "exclude"}]
        response = writer_body(q1, q3, facts)
        self.assertEqual(response["事实清单"][0], {"id": "E1", "doc": "321", "about": "candidate", "fact": "f",
                         "conditions": [{"condition": "A", "effect": "支持"}], "strength": "直接"})
        self.assertEqual(response["正式答案"], [{"id": "F1", "text": "提交的回答"}])
        self.assertNotIn("下一次查询", response)

    def test_reader_preserves_sequence_and_unjudged_placeholders(self):
        rows = [{"step": 1, "passed": True, "parsed": {"intent": "先找\n对象", "got": "无关", "turn": "无"}},
                {"step": 2, "passed": False, "parsed": {"intent": "discard"}}]
        chain = chain_text(rows)
        self.assertEqual(chain, "第 1 步｜想做什么：先找 对象｜拿到什么：无关｜转折：无\n"
                                "第 2 步｜想做什么：（未判）｜拿到什么：（未判）｜转折：（未判）")
        self.assertEqual(reader_body({"题目原文": "q", "条件清单": []}, chain, [])["交出的答案"], "未交卷")

    def test_invalid_json_shape_is_retained_and_truncation_retries_once(self):
        endpoint = Stub([("length", None), ("stop", {"steps": "bad"})])
        with TemporaryDirectory() as d:
            path = Path(d) / "receipt.json"
            row = invoke(path, "R", "prompt", {}, endpoint)
            self.assertFalse(row["passed"])
            self.assertEqual(row["parsed"], {"steps": "bad"})
            self.assertEqual(endpoint.requests[0], endpoint.requests[1])
            self.assertEqual(invoke(path, "R", "prompt", {}, Stub([])), row)

    def test_reader_step_count_and_step_ids_are_detected_independently(self):
        records = {"steps": [{"step": 1}, {"step": 1}]}
        self.assertEqual(step_checks(records, 2), (False, True))
        self.assertEqual(step_checks(records, 3), (True, True))
        self.assertEqual(step_checks(None, 3), (None, None))


if __name__ == "__main__":
    unittest.main()
