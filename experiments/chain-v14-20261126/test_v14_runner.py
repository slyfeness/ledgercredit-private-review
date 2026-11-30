import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from v14_runner import check_answers, collect_pair, invoke, q5_body


class ScriptedEndpoint:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def complete(self, request):
        self.requests.append(request)
        finish, parsed = next(self.replies)
        return dict(request=request, parsed=parsed, finish_reason=finish, error=None, http_status=200)


class RunnerTest(unittest.TestCase):
    def test_only_truncation_retries_and_resume_reuses_exact_wire(self):
        request = {"messages": ["fixture"]}
        endpoint = ScriptedEndpoint([("length", None), ("stop", {"premises": [], "unused": 1})])
        with TemporaryDirectory() as directory:
            path = Path(directory) / "receipt.json"
            call = invoke(path, "QP", request, {"C1"}, endpoint)
            self.assertEqual(call["parsed"], {"premises": []})
            self.assertEqual(endpoint.requests, [request, request])
            self.assertEqual(invoke(path, "QP", request, {"C1"}, ScriptedEndpoint([])), call)
        endpoint = ScriptedEndpoint([("stop", {"premises": "missing list"})])
        with TemporaryDirectory() as directory:
            call = invoke(Path(directory) / "receipt.json", "QP", request, {"C1"}, endpoint)
            self.assertIsNone(call["parsed"])
            self.assertEqual(len(endpoint.requests), 1)

    def test_premise_majority_retains_first_grounded_ballot_and_counts_rejections(self):
        first = {"quote": "made-up premise", "question_phrase": "received an award"}
        second = {"quote": "probably in 2010", "question_phrase": "received an award"}
        third = {"quote": "must have been 2010", "question_phrase": "received an award"}
        source = {"before": "It was probably in 2010. It must have been 2010.",
                  "question": "Who received an award?", "next_text": "Alice Evans fits."}
        record = {"query": "award 2010", "evidence": []}
        votes = [{"parsed": {"premises": [x]}} for x in (first, second, third)]
        qt = {"parsed": {"turns": [{"type": "确认", "object": "Alice Evans", "condition": "C2",
                                    "quote": "Alice Evans fits.", "fact": None}], "believed": "Bob Jones"}}
        qm = {"parsed": {"ignored": ["E9"]}}
        result = check_answers(record, source, ["C1"], votes, qt, qm)
        self.assertEqual(result["premises"], [second])
        self.assertEqual(result["turns"], [])
        self.assertIsNone(result["believed"])
        self.assertEqual(result["ignored"], [])
        for reason in ("quote not found", "unknown condition", "object not named in the thinking", "ineligible fact"):
            self.assertEqual(result["drop_counts"][reason], 1)

    def test_q5_contains_only_current_or_prior_evidence_for_the_named_object(self):
        previous = [{"key": "E1", "about": "Alice Evans", "text": "Past sentence."},
                    {"key": "E2", "about": "Bob Jones", "text": "Unrelated."}]
        body = q5_body({"题目原文": "Question", "条件清单": []}, previous,
                       {"object": "Alice Evans", "reason": "wrong award"})
        self.assertEqual(body, {"题目原文": "Question", "条件清单": [], "对象": "Alice Evans",
                                "理由": "wrong award", "证据原句": [
                                    {"id": "E1", "text": "Past sentence.", "about": "Alice Evans"}]})

    def test_negative_labels_require_both_passes_but_positive_labels_come_from_a(self):
        a = {"labels": ["有进展", "原地打转", "自加限定"]}
        b = {"labels": ["改正", "原地打转"]}
        pair = collect_pair([a], [b])
        self.assertEqual(pair["gated"], {"有进展": 1, "原地打转": 1})
        self.assertEqual(pair["both"], {"原地打转": 1})
        self.assertEqual(pair["exact"], 0)


if __name__ == "__main__":
    unittest.main()
