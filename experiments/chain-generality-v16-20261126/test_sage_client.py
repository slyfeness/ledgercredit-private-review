from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect_sage import Judge, usable_conditions


class Dummy:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def complete(self, request):
        self.requests.append(request)
        parsed = next(self.responses)
        return dict(request=request, finish_reason="stop", parsed=parsed, error=None,
                    elapsed_seconds=0.1, output_tokens=9, raw_response="response")


class ClientTest(unittest.TestCase):
    def test_q0_makes_one_extra_attempt_for_missing_conditions(self):
        conditions = [{"id": "A", "text": "Asked: an object."}]
        service = Dummy([{"conditions": None}, {"conditions": conditions, "answer_type": None}])
        with TemporaryDirectory() as path:
            judge = Judge(Path(path), service, lambda *args: None)
            result = judge("Q0", "prompt", {"题目原文": "question"})
            self.assertEqual(usable_conditions(result), conditions)
            self.assertTrue(judge.rows[0]["retried"])
            self.assertEqual(service.requests[0], service.requests[1])

    def test_other_kinds_return_dict_verbatim(self):
        raw = {"conditions": None, "bet": "", "other": True}
        with TemporaryDirectory() as path:
            judge = Judge(Path(path), Dummy([raw]), lambda *args: None)
            self.assertIs(judge("Q", "prompt", {}), raw)


if __name__ == "__main__":
    unittest.main()
