"""Purely fictional fixtures for the universal ledger."""
import unittest

from ledger_v18 import UNKNOWN, document_sentences, run_chain


PROMPTS = dict.fromkeys(("T", "D", "Q", "V"), "")
COND = [{"id": k, "text": k} for k in ("c1", "c2", "A")]


def stage(n, query, thought=(), docs=(), answer=()):
    return dict(step=n, query=[query], after=[dict(id=f"N{i}", text=t) for i, t in enumerate(thought, 1)],
                answer=[dict(id=f"ANS{i}", text=t) for i, t in enumerate(answer, 1)],
                docs=[dict(doc=doc, title=doc, status=status, text=text) for doc, status, text in docs])


def target(obj, repeat=None, premises=()):
    return dict(targets=[dict(object=obj, conditions=["c1"])], repeat_of=repeat, premises=list(premises))


def fact(obj, ids=("S1",), links=(("c1", "支持"),)):
    return dict(object=obj, sent_ids=list(ids), conditions=[dict(id=k, effect=v) for k,v in links])


def reaction(eid, label, sid=None, reason=None):
    return dict(id=eid, reaction=label, said_in=sid, reason=reason)


def delta(bet=None, reactions=(), memory=(), conflicts=()):
    return dict(bet=bet, reactions=list(reactions), new_memory_claims=list(memory), new_true_conflicts=list(conflicts))


class Mock:
    def __init__(self, **answers):
        self.answers = answers
        self.calls = []

    def __call__(self, kind, prompt, body, slot):
        self.calls.append((kind, body, slot))
        return self.answers.get(kind, {}).get(slot)


def run(stages, judge):
    return run_chain(dict(question="Which artisan made the device?", conditions=COND, steps=stages), judge, PROMPTS)


class Universal(unittest.TestCase):
    def test_numbered_returns_restore_original_and_reject_unknown_ids(self):
        text = "title: Device. Report\r\n\r\nMira Talven designed it. Second clue!\n"
        parts = document_sentences(text)
        self.assertEqual("".join(s["text"] for s in parts), text)
        self.assertEqual(parts[0]["text"], "title: Device. Report\r\n")
        m = Mock(T={"1/T":target("Mira Talven")}, D={"1/D1":{"facts":[fact("Mira Talven", (parts[-2]["id"],)),
                            fact("Mira Talven", ("N1",))]}})
        row = run([stage(1, "Mira Talven design", docs=[("d1", "新", text)])], m)[0]
        self.assertEqual(len(row["got"]), 1)
        self.assertEqual(row["got"][0]["quote"], parts[-2]["text"])
        self.assertEqual(row["calls"]["D"][0]["audit"]["invalid_sent_ids"], 1)

    def test_query_does_not_accept_invented_object(self):
        m = Mock(T={"1/T":target("Mira Talven")})
        row = run([stage(1, "artisan of the device")], m)[0]
        self.assertEqual(row["intent"]["targets"][0]["object"], UNKNOWN)
        self.assertEqual(row["intent"]["audit"]["outside_query_objects"], 1)

    def test_open_uses_document_and_offset_and_preserves_bet(self):
        m = Mock(T={"1/T":target("Mira Talven")}, Q={"1/Q":delta("Mira Talven")})
        rows = run([stage(1, "Mira Talven", ["Mira Talven is the artisan."]),
                    stage(2,"open source:31 offset 2"), stage(3,"open source:31 offset 4"),
                    stage(4,{"tool":"open","arguments":{"docid":"source:31","offset":2}})], m)
        self.assertEqual([r["intent"]["action"] for r in rows], ["search","open","open","open"])
        self.assertEqual([r["parsed"]["repeat_of"] for r in rows], [None,None,None,2])
        self.assertEqual(rows[3]["ledger_after"]["bet"], "Mira Talven")
        self.assertEqual(sum(kind == "T" for kind, _, _ in m.calls), 1)

    def test_legacy_open_titles_and_unknown_open_are_not_searches(self):
        m = Mock()
        rows = run([stage(i,q) for i,q in enumerate(
                    ["open Archive Device Registry","open None","open None","open Archive Device Registry"],1)],m)
        self.assertEqual([r["intent"]["action"] for r in rows], ["open"]*4)
        self.assertEqual([r["parsed"]["repeat_of"] for r in rows],[None,None,None,1])
        self.assertEqual(m.calls[0][0], "Q")

    def test_read_in_thought_is_prioritized_and_capped(self):
        m = Mock(T={"1/T":target("Mira Talven")}, D={"1/D1":{"facts":[fact("Mira Talven")]},
            "1/D2":{"facts":[fact("Rova Delmin", (f"S{i}",)) for i in range(1, 4)]}})
        row = run([stage(1,"Mira Talven",["Rova Delmin fits."],
            [("d1","新","Mira Talven fits."), ("d2","新","Rova Delmin clue one. Rova Delmin clue two. Rova Delmin clue three.")])],m)[0]
        self.assertEqual([f["object"] for f in row["evidence"]], ["Rova Delmin","Rova Delmin","Mira Talven"])

    def test_bystander_with_hard_denial_is_not_promoted(self):
        both = (("c1","支持"),("c2","支持"))
        m = Mock(D={"1/D1":{"facts":[fact("Rova Delmin", links=both), fact("Vexa Norrel",links=both)]},
                    "1/D2":{"facts":[fact("Rova Delmin",links=(("A","否定"),))]}})
        row = run([stage(1,"artisan",docs=[("d1","新","Two artisans listed."),("d2","新","Hard contradiction.")])],m)[0]
        self.assertEqual([f["object"] for f in row["evidence"]], ["Vexa Norrel"])
        self.assertEqual(row["audit"]["bystander_denied"],1)

    def test_repeated_document_can_be_adopted_but_not_missed(self):
        m = Mock(T={"1/T":target("Mira Talven")}, D={"1/D1":{"facts":[fact("Mira Talven")]}},
              Q={"2/Q":delta("Mira Talven",[reaction("E1","采纳","N1")]),
                 "3/Q":delta("Mira Talven",[reaction("E1","没提")])})
        old = ("source:31","earlier","Mira Talven built it.")
        steps = [stage(1,"Mira Talven",docs=[("source:31","新",old[2])]),
                 stage(2,"revisit",["In source:31, Mira Talven built it."],[old]),
                 stage(3,"again",["Mira Talven is the subject."],[old])]
        for visited in steps[1:]:
            del visited["docs"][0]["text"]
        rows = run(steps,m)
        self.assertEqual(rows[1]["evidence"][0]["source_step"],1)
        self.assertIn("回头采纳", rows[1]["parsed"]["turn_types"])
        self.assertEqual(rows[2]["unheeded"],[])

    def test_memory_delta_deduplicates_and_checks_document_support(self):
        mem = {"object":"Mira Talven","condition":"c1","said_in":"N1"}
        another = mem | {"condition":"c2"}
        m = Mock(D={"1/D1":{"facts":[fact("Mira Talven")]}},
                 Q={"1/Q":delta(memory=[mem,another]),"2/Q":delta(memory=[mem,another])})
        rows = run([stage(1,"device",["Mira Talven learned and made it."],[("d1","新","Mira Talven built it.")]),
                    stage(2,"training",["Mira Talven learned and made it."])],m)
        self.assertEqual([e["condition"] for e in rows[0]["state_changes"] if e["type"]=="记忆主张"],["c2"])
        self.assertEqual(rows[1]["state_changes"],[])

    def test_locator_rejects_evidence_ids_even_when_seen(self):
        m = Mock(T={"1/T":target("Mira Talven")},D={"1/D1":{"facts":[fact("Mira Talven")]}},
                  Q={"1/Q":delta(reactions=[reaction("E1","采纳","E1")])})
        row = run([stage(1,"Mira Talven",["Mira Talven made it."],[("d1","新","Mira Talven built it.")])],m)[0]
        self.assertEqual(row["verified_q"]["audit"]["locator_wrong_namespace"],1)
        self.assertEqual(row["ledger_after"]["confirmed"],[])

    def test_v_uses_neighborhood_and_conflict_clears(self):
        obj = "Mira Talven"
        c = dict(object=obj,condition="c1",said_in="N1",explicit_abandon=False)
        m = Mock(T={f"{i}/T":target(obj) for i in range(1,4)},D={"2/D1":{"facts":[fact(obj)]},
            "3/D1":{"facts":[fact(obj,links=(("c2","否定"),))]}},
            Q={"1/Q":delta(obj,conflicts=[c]),"2/Q":delta(obj,[reaction("E1","采纳","N1")]),
               "3/Q":delta(reactions=[reaction("E1","否定","N1","different material")])},
            V={"3/V1":{"verdict":"成立"}})
        rows = run([stage(1,obj,["Mira Talven worked elsewhere, contradicting the clue."]),
                    stage(2,obj,["Mira Talven satisfies it."],[("d1","新","Mira Talven meets criterion.")]),
                    stage(3,obj,["Mira Talven used a different material.","This rules that candidate out."],
                          [("d2","新","The material does not fit.")])],m)
        self.assertEqual(len(rows[0]["ledger_after"]["conflicts"]),1)
        self.assertEqual(rows[1]["ledger_after"]["conflicts"],[])
        vbody = next(b for k,b,_ in m.calls if k=="V")
        self.assertEqual([x["id"] for x in vbody["context"]],["N1","N2"])
        self.assertNotIn("reference_answer",vbody)


if __name__ == "__main__":
    unittest.main()
