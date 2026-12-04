import json
import sys
import unittest
from pathlib import Path

from diagnose import segments, payload_blocks, parse_natural, reconstruct

folder = Path(__file__).resolve().parents[1] / "narr49"
if folder.is_dir():
    sys.path.insert(0, str(folder))
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_narr49 import fixture


class Tests(unittest.TestCase):
    def test_duplicate_final_is_removed_from_thought(self):
        x = fixture()
        x["stages"][-1]["after"] = "I will submit.\n\nAvela."
        x["final"] = {"submitted": True, "text": "Avela."}
        self.assertEqual(segments(x, "submitted")[-1]["text"], "I will submit.")
        self.assertEqual(segments(x, "submitted")[-1]["answer"], "Avela.")

    def test_windows_own_every_record_once(self):
        x = fixture()
        a = payload_blocks(x, "budget", 1, 1, "combined")
        b = payload_blocks(x, "budget", 2, 2, "combined")
        whole = payload_blocks(x, "budget", 1, 2, "combined")
        self.assertEqual(a + b, whole)
        self.assertEqual(sum("The launch date matters" in c["text"] for c in whole), 1)

    def test_split_isolation_and_repeat(self):
        x = fixture()
        obs = payload_blocks(x, "budget", 1, 2, "evidence")
        cog = payload_blocks(x, "budget", 1, 2, "cognition")
        self.assertEqual({x["kind"] for x in obs}, {"observation"})
        self.assertEqual({x["kind"] for x in cog}, {"cognition", "query"})
        self.assertIn("repeat_omitted", json.dumps(obs))
        self.assertEqual(sum(x["text"].startswith("Avela launched") for x in obs), 1)

    def test_keep_multiline_and_validate_scope(self):
        x = fixture()
        output = "[材料 O1 / 01]\n相关需求：C1\n材料内容：Avela in 1902\n关键原文：Avela launched in 1902.\n[认知 T2]\n实际认知：some other window"
        blocks = payload_blocks(x, "budget", 1, 1, "combined")
        parsed = parse_natural(output)
        ledger = reconstruct(x, {"needs":[{"id":"C1","text":"launch"}]}, "budget", [(blocks, parsed)])
        self.assertEqual(ledger["records"][0]["status"], "located")
        self.assertEqual(ledger["records"][1]["status"], "out_of_scope")
        self.assertEqual(ledger["timeline"][1]["observed_queries"][0]["query"], "Avela record")
        self.assertIsNone(ledger["timeline"][1]["understanding_segment"])


if __name__ == "__main__":
    unittest.main()
