"""Offline v17-clean regressions with fictional trajectories."""
import unittest

from ledger_v17 import new_ledger, run_chain, filter_premises, is_unknown, project, resolve_quote


def stage(num, query, thought, docs=(), answer=None):
    return dict(step=num, query=[query], before=[], after=[dict(id="N1", text=thought)],
                docs=[dict(doc=key, title=key, text=value, status="新") for key, value in docs],
                answer=[] if answer is None else [dict(id="ANS1", text=answer)])


def fact(name, quote, cid="c1", effect="支持", strength="强", **extras):
    return dict(object=name, quote=quote, strength=strength,
                conditions=[dict(id=cid, effect=effect)], **extras)


def reaction(fid, label, quote="", said_in="N1", **fields):
    return dict(id=fid, reaction=label, said_in=said_in, quote=quote, **fields)


def result(bet=None, reactions=(), conflicts=(), memories=()):
    return dict(bet=bet, fact_reactions=list(reactions), true_conflicts=list(conflicts),
                memory_claims=list(memories))


def target(name="Ada North", repeat=None, premises=()):
    return dict(targets=[dict(object=name, conditions=["c1"])], repeat_of=repeat,
                premises=[dict(quote=p) for p in premises], still_used=[])


PROMPTS = {kind: kind for kind in ("T", "D", "Q", "V")}
CONDITIONS = [dict(id="c1", text="The person played for North City."),
              dict(id="c2", text="The person formerly taught."),
              dict(id="A", text="The author’s wife by name.")]


class Judge:
    def __init__(self, **responses):
        self.responses = {k: iter(value) for k, value in responses.items()}
        self.calls = []

    def __call__(self, kind, prompt, body, receipt_key):
        self.calls.append((kind, body))
        return next(self.responses[kind])

    def inputs(self, kind):
        return [body for k, body in self.calls if k == kind]


class TestClean(unittest.TestCase):
    def chain(self, judge, steps):
        case = dict(question="Who is the author’s wife?", conditions=CONDITIONS, answer_type="person", steps=steps)
        return run_chain(case, judge, PROMPTS)

    def test_only_quoted_adoption_confirms_and_explicit_no_mention_dedups(self):
        d = dict(facts=[fact("Ada North", "Ada North played"), fact("Ada North", "Ada North taught", "c2"),
                        fact("Ivo West", "Ivo West taught", "c2", strength="弱")])
        st = stage(1, "Ada North", "I still need to check.", [("1", "Ada North played. Ada North taught. Ivo West taught.")])
        for label, expected in (("没提", 1), ("采纳", 0)):
            judge = Judge(T=[target()], D=[d], Q=[result("Ada North", [
                reaction("F1", label, said_in="N404"), reaction("F2", label, said_in="N404")])])
            row = self.chain(judge, [st])[0]
            self.assertEqual(len(row["parsed"]["missed"]), expected)
            self.assertEqual(row["ledger_after"]["confirmed"], [])
            self.assertEqual(len(judge.inputs("Q")[0]["strong_facts"]), 2)
        judge = Judge(T=[target()], D=[d], Q=[result("Ada North", [
            reaction("F1", "采纳", "Ada North played"), reaction("F2", "没提")])])
        st["after"][0]["text"] = "Ada North played, matching the clue."
        row = self.chain(judge, [st])[0]
        self.assertEqual(len(row["ledger_after"]["confirmed"]), 1)
        self.assertEqual(len(row["parsed"]["missed"]), 1)

    def test_invalid_unknowns_and_premises(self):
        for name in ("未知（妻子）", "wiki25:923709", "docid 12", "author", "the author's wife",
                     "international organization", "[923709]", "Olympic Games", "Padma Award"):
            self.assertTrue(is_unknown(name, as_bet=True), name)
        p = ["north modern ocean invented", "Ada North", "wiki25:923709", "only after 1990",
             "a long quoted statement about what a fictional person did yesterday"]
        found = filter_premises([dict(quote=x) for x in p], "keywords", "north modern ocean",
                                ["Ada North"], " ".join(p))
        self.assertEqual([v["quote"] for v in found], ["only after 1990"])
        judge = Judge(T=[target("未知（妻子）")], Q=[result("未知（妻子）")])
        row = self.chain(judge, [stage(1, "find wife", "未知（妻子）")])[0]
        self.assertIsNone(row["parsed"]["bet"])
        self.assertFalse(row["ledger_after"]["candidates"])

    def test_multi_hop_preserves_confirmed_without_explicit_rejection(self):
        rows = self.chain(Judge(T=[target(), target("Ivo West")],
                                D=[dict(facts=[fact("Ada North", "Ada North played")])],
                                Q=[result("Ada North", [reaction("F1", "采纳", "Ada North played")]),
                                   result("Ivo West")]),
                          [stage(1, "Ada North", "Ada North played.", [("1", "Ada North played")]),
                           stage(2, "Ivo West", "Ivo West is the next person.")])
        self.assertNotIn("否定", rows[1]["parsed"]["turn_types"])
        self.assertEqual(rows[1]["ledger_after"]["confirmed"][0]["object"], "Ada North")

    def test_conflict_clears_on_later_adoption_and_ignores_missing_information(self):
        conflicts = [dict(object="Ada North", condition="c1", said_in="N1", quote="Ada North never played"),
                     dict(object="Ada North", condition="c2", said_in="N2", quote="still need to check")]
        judge = Judge(T=[target(), target()],
                      D=[dict(facts=[fact("Ada North", "Ada North played")])],
                      Q=[result("Ada North", conflicts=conflicts),
                         result("Ada North", [reaction("F1", "采纳", "Ada North played")])])
        first = stage(1, "Ada North", "Ada North never played.")
        first["after"].append(dict(id="N2", text="I still need to check."))
        rows = self.chain(judge, [first,
                                  stage(2, "Ada North", "Ada North played. It matches.",
                                        [("2", "Ada North played")], "Ada North")])
        self.assertEqual([r["condition"] for r in rows[0]["ledger_after"]["conflicts"]], ["c1"])
        self.assertFalse(rows[1]["ledger_after"]["conflicts"])
        self.assertEqual(rows[1]["parsed"]["submission_conflicts"], [])

    def test_gold_privacy_d_focus_and_verified_v(self):
        d = dict(facts=[fact("Ada North", "Ada North never played", effect="否定", answer_relation="通往答案")])
        judge = Judge(T=[target(), target("Ivo West")], D=[d],
                      Q=[result("Ada North"),
                         result("Ivo West", [reaction("F1", "否定", "Ada North never played", reason="not a verbatim reason")])],
                      V=[dict(verdict="成立", contradicted_by=[])])
        rows = self.chain(judge, [stage(1, "Ada North", "Ada North fits."),
                                  stage(2, "Ivo West", "Ada North never played. Ivo West fits.",
                                        [("2", "Ada North never played")])])
        self.assertIn("Ada North", repr(judge.inputs("D")[0]["focus"]))
        self.assertNotIn("通往答案", repr(rows[1]["got"]))
        self.assertEqual(len(judge.inputs("V")), 1)
        self.assertEqual(judge.inputs("V")[0]["放弃的理由（原话）"], "Ada North never played. Ivo West fits.")
        for body in judge.inputs("Q") + judge.inputs("V"):
            self.assertNotIn("answer_relation", repr(body))
            self.assertNotIn("opaque reference", repr(body))
        self.assertEqual(rows[1]["ledger_after"]["rejected"][0]["object"], "Ada North")

    def test_latest_repeat_output(self):
        judge = Judge(T=[target(), target(repeat=1), target(repeat=1)], Q=[result()] * 3)
        rows = self.chain(judge, [stage(i, "Ada North", "") for i in (1, 2, 3)])
        self.assertEqual([r["parsed"]["repeat_of"] for r in rows], [None, 1, 2])


    def test_ellipsis_backfills_only_ordered_bounded_continuous_text(self):
        text = "Before " + "First exact phrase, extra original wording, then last exact phrase" + " after."
        expected = "First exact phrase, extra original wording, then last exact phrase"
        for mark in ("...", "…"):
            self.assertEqual(resolve_quote(f"First exact phrase {mark} last exact phrase", text), expected)
        self.assertIsNone(resolve_quote("last exact phrase ... First exact phrase", text))
        far = "First exact phrase " + "x" * 390 + " last exact phrase"
        self.assertIsNone(resolve_quote("First exact phrase ... last exact phrase", far))
        self.assertIsNone(resolve_quote("First exact phrase ... invented clause ... last exact phrase", text))

    def test_punctuation_backfills_original(self):
        self.assertEqual(resolve_quote("Ada North ended her tenure.",
                                       "Other news. Ada North ended her tenure, and moved."),
                         "Ada North ended her tenure,")
        self.assertIsNone(resolve_quote("Ada North quit in July.", "Ada North quit in June."))

    def test_denial_promotes_weak_fact_into_q_without_named_focus(self):
        judge = Judge(T=[target("未知")],
                      D=[dict(facts=[fact("Ada North", "Ada North never played.", effect="否定", strength="弱")])],
                      Q=[result()])
        self.chain(judge, [stage(1, "look up the club", "Still looking.", [("1", "Ada North never played.")])])
        self.assertEqual(judge.inputs("Q")[0]["strong_facts"][0]["strength"], "强")

    def test_said_in_alone_logs_verbatim_and_missing_index_stays_unjudged(self):
        d = dict(facts=[fact("Ada North", "Ada North played.")])
        step = stage(1, "Ada North", "Ada North played. That settles it.")
        step["docs"] = [dict(doc="x", title="x", text="Ada North played.", status="新")]
        for segment in ("N1", None):
            judge = Judge(T=[target()], D=[d],
                          Q=[result("Ada North", [dict(id="F1", reaction="采纳", said_in=segment)])])
            row = self.chain(judge, [step])[0]
            if segment:
                self.assertEqual(row["verified_q"]["reactions"]["F1"]["quote"], step["after"][0]["text"])
                self.assertIn("确认", row["parsed"]["turn_types"])
            else:
                self.assertEqual(row["verified_q"]["missing_reactions"], ["F1"])
                self.assertEqual(len(row["verified_q"]["missing_index_mentions"]), 1)
                self.assertNotIn("确认", row["parsed"]["turn_types"])


if __name__ == "__main__":
    unittest.main()

