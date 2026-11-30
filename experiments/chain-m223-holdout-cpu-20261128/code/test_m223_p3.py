"""Regression checks for the narrowly scoped P3 candidate qualification."""
import unittest

import test_m22
from test_v21 import A, B, doc, item, q, stage, targets


class P3Qualification(unittest.TestCase):
    def with_rejection(self, placement="none", reference=B, label="关键线索", support=True):
        evidence=[("denial", f"{A} opened in 1980.")]
        if support:
            evidence.append(("support", f"{A} was identified by the archive."))
        first = stage(1, "look up regional records", f"Reject {A}: it opened in 1980. The archive identified {A}.", evidence)
        reject = item(action="否定", ids=("E1", "E2") if support else ("E1",))
        prefix = []
        outputs = {}
        if placement == "prior":
            prefix = [stage(1, A, f"I will pursue {A}.")]
            outputs["1/Q"] = q(A)
        elif placement == "candidate":
            prefix = [stage(1, A, f"I will pursue {A}."),
                      stage(2, "alternative", f"I will pursue {B} instead.")]
            outputs.update({"1/Q": q(A), "2/Q": q(B)})
        n = len(prefix) + 1
        first["step"] = n
        outputs[f"{n}/T"] = targets("未知", None, ())
        outputs[f"{n}/D1"] = doc(effect="否定", requires="opening date", conflict_span="opened in 1980")
        if support:
            outputs[f"{n}/D2"] = doc()
            outputs[f"{n}/D2"]["facts"][0]["conditions"] = [{"id":"A","effect":"支持"}]
        outputs[f"{n}/Q"] = q(A if placement == "chosen" else None, discussed=[reject])
        chain, _ = test_m22.M22().replay([*prefix,first],outputs,reference=reference,label=label,m222=True)
        matches = [signal for signal in chain[-1]["mechanism_evidence"] if signal["rule"] == "P3"]
        return chain[-1], matches

    def test_supported_and_denied_bystander_does_not_earn_progress(self):
        row, hits = self.with_rejection()
        self.assertEqual(row["q_verified"]["discussed"][0]["action"], "否定")
        self.assertFalse(hits)

    def test_explicit_candidates_keep_progress_for_valid_abandonment(self):
        for placement in ("chosen","prior","candidate"):
            with self.subTest(placement=placement):
                row,hits=self.with_rejection(placement)
                self.assertEqual(len(hits),1,(placement,row["mechanism_evidence"],row["q_verified"]))

    def test_gold_reference_exempts_explicit_candidate(self):
        self.assertFalse(self.with_rejection("chosen", reference=A)[1])

    def test_g_identified_answer_exempts_explicit_candidate(self):
        self.assertFalse(self.with_rejection("chosen",label="命中答案")[1])

    def test_g_identified_answer_on_denial_also_exempts_explicit_candidate(self):
        self.assertFalse(self.with_rejection("chosen",label="命中答案",support=False)[1])

