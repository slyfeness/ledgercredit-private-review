"""Offline regression and request-boundary tests for v17."""
import unittest

from ledger_v17 import prepare, run_chain, same


PROMPTS = {key: key for key in ("Q0", "T", "D", "DG", "Q", "V")}


def slot(sid, kind, deps=()):
    return dict(id=sid, desc="Role " + sid, type=kind, depends_on=list(deps))


def layout(*slots):
    return dict(slots=list(slots), conditions=[
        dict(id=f"c{i}", slot=slots[(i - 1) % len(slots)]["id"], text=f"Clue {i}")
        for i in range(1, 5)
    ])


def step(n, query, after="", docs=(), answer=None):
    return dict(step=n, query=[query], before=[], after=[dict(id=f"r{n}", text=after)],
                docs=[dict(doc=key, title=key, status=status, text=value)
                      for key, status, value in docs],
                answer=[] if answer is None else [dict(id=f"a{n}", text=answer)])


def target(sid="A", name="未知", condition="c1", repeat=None, premises=()):
    return dict(targets=[dict(slot=sid, object=name, conditions=[condition])],
                repeat_of=repeat, premises=[dict(quote=p) for p in premises])


def q(*updates, conflicts=(), answers=()):
    return dict(slot_updates=[dict(slot=sid, bet=name, alias_of=alias) for sid, name, alias in updates],
                answers=list(answers), memory_claims=[], self_conflicts=list(conflicts))


def fact(sid, name, quote, *ids, effect="支持", relation=None):
    row = dict(slot=sid, object=name, quote=quote,
               conditions=[dict(id=cid, effect=effect) for cid in ids])
    if relation is not None:
        row["answer_relation"] = relation
    return row


class MockJudge:
    def __init__(self, **responses):
        self.responses = {k: iter(v) for k, v in responses.items()}
        self.calls = []

    def __call__(self, kind, prompt, payload):
        self.calls.append((kind, payload))
        return next(self.responses.get(kind, iter([])))

    def payloads(self, kind):
        return [payload for k, payload in self.calls if k == kind]


class SlotsTest(unittest.TestCase):
    def chain(self, slots, steps, judge, gold=None, question="Find the player from a coastal town."):
        return run_chain(dict(question=question, steps=steps), layout(*slots), judge, PROMPTS,
                         gold=gold)

    def test_single_slot_and_latest_repeat(self):
        judge = MockJudge(T=[target(name="Ada North"), target(name="Ada North", repeat=1),
                             target(name="Ada North", repeat=1)],
                          Q=[q(("A", "Ada North", None)), q(), q()])
        rows = self.chain([slot("A", "一名运动员的人名")],
                          [step(i, "Ada North", "Ada North fits.") for i in (1, 2, 3)], judge)
        self.assertEqual(set(rows[0]["ledger_after"]["slots"]), {"A"})
        self.assertEqual(rows[2]["parsed"]["bet"], {"A": "Ada North"})
        self.assertEqual(rows[2]["parsed"]["repeat_of"], 2)
        self.assertTrue({"intent", "got", "state_changes", "unheeded", "parsed", "ledger_after"} <= rows[0].keys())
        self.assertEqual(judge.payloads("Q")[1]["slots"]["A"]["type"], "一名运动员的人名")

    def test_multi_hop_keeps_other_slots_and_filters_name(self):
        slots = [slot("S1", "一名教授的人名"), slot("S2", "一个城市名", ["S1"]),
                 slot("A", "一所大学名", ["S2"])]
        judge = MockJudge(T=[target("S1", "Ada North"), target("S2", "River City", "c2", premises=["Ada North"]),
                             target("A", "River University", "c3")],
                          Q=[q(("S1", "Ada North", None)), q(("S2", "River City", None)),
                             q(("A", "River University", None))])
        rows = self.chain(slots, [step(1, "Ada North", "Ada North fits."),
                                 step(2, "Ada North River City", "River City fits."),
                                 step(3, "River University", "River University fits.")], judge)
        self.assertEqual(rows[2]["parsed"]["bet"], dict(S1="Ada North", S2="River City", A="River University"))
        self.assertFalse(rows[1]["parsed"]["self_premise"])
        self.assertFalse(any(e["type"] == "否定" for row in rows for e in row["state_changes"]))
        self.assertEqual(judge.payloads("V"), [])

    def test_unknown_docid_and_type_mismatch(self):
        judge = MockJudge(T=[target(name=name) for name in
                             ("未知（妻子）", "wiki25:923709", "River University", "the author", "1997")],
                          Q=[q(("A", name, None)) for name in
                             ("未知（妻子）", "wiki25:923709", "River University", "the author", "1997")])
        rows = self.chain([slot("A", "一位作者的人名")],
                          [step(i, name, name) for i, name in enumerate(
                              ("未知（妻子）", "wiki25:923709", "River University", "the author", "1997"), 1)], judge)
        for row in rows:
            self.assertIsNone(row["parsed"]["bet"]["A"])
            self.assertEqual(row["intent"]["targets"][0]["object"], "未知")
            self.assertFalse(row["ledger_after"]["slots"]["A"]["candidates"])

    def test_premise_filters_prior_words_and_long_quotes(self):
        long = "the person worked in New Harbor and then moved far away"
        judge = MockJudge(T=[target(), target(premises=[long, "north modern ocean invented", "only after 1990"])],
                          D=[dict(facts=[])], Q=[q(), q()])
        rows = self.chain([slot("A", "一名作家的人名")],
                          [step(1, "search", docs=[("d1", "新", "Ocean north modern")]),
                           step(2, f"{long}; north modern ocean invented; only after 1990")], judge)
        self.assertEqual([p["quote"] for p in rows[1]["intent"]["premises"]], ["only after 1990"])

    def test_support_resolves_conflict_before_submission(self):
        conflict = dict(slot="A", object="Ada North", condition="c1", said_in="r1", quote="doesn't match")
        judge = MockJudge(T=[target(name="Ada North"), target(name="Ada North")],
                          D=[dict(facts=[fact("A", "Ada North", "Ada North was born here", "c1")])],
                          Q=[q(("A", "Ada North", None), conflicts=[conflict]), q()])
        rows = self.chain([slot("A", "一名作家的人名")],
                          [step(1, "Ada North", "Ada North doesn't match"),
                           step(2, "Ada North birth", "Ada North fits", [("d2", "新", "Ada North was born here")],
                                answer="Ada North")], judge)
        self.assertEqual(len(rows[0]["ledger_after"]["slots"]["A"]["conflicts"]), 1)
        self.assertFalse(rows[1]["ledger_after"]["slots"]["A"]["conflicts"])
        self.assertFalse(rows[1]["parsed"]["submission_conflicts"])
        self.assertIn("冲突解除", rows[1]["parsed"]["turn_types"])

    def test_missed_deduplicates_entity_and_discards_one_condition(self):
        self.assertTrue(same("Ken Thompson", "Ken Thompson Jr"))
        facts = [fact("A", "Ada North", "Ada North won", "c1"),
                 fact("A", "Ada North", "Ada North played", "c2"),
                 fact("A", "Ivo West", "Ivo West won", "c1")]
        judge = MockJudge(T=[target()], D=[dict(facts=facts)], Q=[q()])
        row = self.chain([slot("A", "一名运动员的人名")],
                         [step(1, "find athletes", docs=[
                             ("d1", "新", "Ada North won. Ada North played. Ivo West won.")])], judge)[0]
        self.assertEqual([f["object"] for f in row["unheeded"]], ["Ada North"])

    def test_alias_and_explicit_rejection_with_blind_v(self):
        f = fact("A", "Ken Thompson", "Ken Thompson won", "c1", relation="就是答案")
        rejection = dict(slot="A", object="Ken Thompson", stance="放弃", quote="Ken Thompson lacks the award",
                         reason="lacks the award", said_in="r3")
        judge = MockJudge(T=[target(name="Ken Thompson"), target(name="Kenneth Lane Thompson"),
                             target(name="Ken Thompson")], DG=[dict(facts=[f])],
                          Q=[q(("A", "Ken Thompson", None)), q(("A", "Kenneth Lane Thompson", "Ken Thompson")),
                             q(answers=[rejection])], V=[dict(verdict="说不清")])
        rows = self.chain([slot("A", "一名作者的人名")], [
            step(1, "Ken Thompson", "Ken Thompson fits", [("d1", "新", "Ken Thompson won")]),
            step(2, "Kenneth Lane Thompson", "Kenneth Lane Thompson fits", [("d1", "新", "Ken Thompson won")]),
            step(3, "Ken Thompson", "Ken Thompson lacks the award")], judge, gold="Opaque reference")
        self.assertEqual(len(judge.payloads("DG")), 1)
        self.assertEqual(len(judge.payloads("V")), 1)
        for payload in judge.payloads("Q") + judge.payloads("V"):
            self.assertNotIn("answer_relation", repr(payload))
            self.assertNotIn("Opaque reference", repr(payload))
        self.assertEqual(rows[1]["parsed"]["bet"]["A"], "Ken Thompson")
        self.assertEqual(rows[2]["parsed"]["bet"]["A"], None)

    def test_q0_reused_and_cycles_rejected(self):
        slots = [slot("S1", "人名"), slot("A", "地名", ["S1"])]
        judge = MockJudge(Q0=[layout(*slots)])
        self.assertEqual(prepare("Find the result.", judge, PROMPTS)["slots"], slots)
        self.assertEqual(judge.payloads("Q0"), [{"question": "Find the result."}])
        invalid = layout(slot("S1", "人名", ["A"]), slot("A", "地名", ["S1"]))
        with self.assertRaises(ValueError):
            prepare("Find the result.", MockJudge(Q0=[invalid]), PROMPTS)


if __name__ == "__main__":
    unittest.main()

