from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect_v163 import Caller, GOLD_FIELD, make_sample_wire
import ledger_v163 as ledger


class Stub:
    def __init__(self):
        self.wires = []

    def complete(self, request):
        self.wires.append(request)
        parsed = {"targets": [], "same_target_as": [], "premises": [], "still_used": [], "keep": None}
        return dict(request=request, parsed=parsed, raw_response="raw", error=None, finish_reason="stop",
                    elapsed_seconds=0.2, output_tokens=20)


class ClientTest(unittest.TestCase):
    def test_voting_wrapper_uses_each_expected_seed_and_keeps_dict_fields(self):
        with TemporaryDirectory() as folder:
            client = Stub()
            caller = Caller(Path(folder), "b", "answer", client, lambda *args: None)
            voted = ledger.make_voting_judge(caller, n=3)("T", "frozen", {})
            self.assertEqual([(w["temperature"], w["seed"]) for w in client.wires],
                             [(0, 2026112004), (0.7, 2026112015), (0.7, 2026112016)])
            self.assertEqual([row["sample"] for row in caller.rows], [0, 1, 2])
            self.assertTrue(all("keep" in row and row["keep"] is None for row in voted["_samples"]))
        self.assertEqual(make_sample_wire("frozen", {}, "a", 2)["seed"], 2026112006)

    def test_protects_gold_on_all_non_dg_calls(self):
        with TemporaryDirectory() as folder:
            client = Stub()
            caller = Caller(Path(folder), "a", "answer", client, lambda *args: None)
            with self.assertRaises(AssertionError):
                caller("Q", "frozen", {"nested": [{GOLD_FIELD: "answer"}]})
            self.assertEqual(client.wires, [])
            caller("DG", "frozen", {GOLD_FIELD: "answer"})
            self.assertEqual(len(client.wires), 1)
