"""Purely fictional fixtures for the universal ledger."""
import unittest

from ledger_v182 import UNKNOWN, document_sentences, run_chain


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
            V={"3/V1":{"actually_rejected":True,"verdict":"成立"}})
        rows = run([stage(1,obj,["Mira Talven worked elsewhere, contradicting the clue."]),
                    stage(2,obj,["Mira Talven satisfies it."],[("d1","新","Mira Talven meets criterion.")]),
                    stage(3,obj,["Mira Talven used a different material.","This rules that candidate out."],
                          [("d2","新","The material does not fit.")])],m)
        self.assertEqual(len(rows[0]["ledger_after"]["conflicts"]),1)
        self.assertEqual(rows[1]["ledger_after"]["conflicts"],[])
        vbody = next(b for k,b,_ in m.calls if k=="V")
        self.assertEqual([x["id"] for x in vbody["context"]],["N1","N2"])
        self.assertNotIn("reference_answer",vbody)



class V181(unittest.TestCase):
    def test_d_is_stateless_five_fact_cap_and_generic_filter(self):
        invalid = ("1973–04–09", "Section A12", "Part IV", "Best award", "blog", "Winner #2")
        from ledger_v182 import usable
        self.assertFalse(any(usable(obj) for obj in invalid if obj != "Best award"))
        self.assertTrue(usable("The Winning Post"))
        names = ["Mira Talven", "Vexa Norrel", "Rova Delmin", "Dala Selvi", "Mira Cerun", "Arno Vetra"]
        mock = Mock(T={"1/T":target(names[0])}, D={"1/D1":{"facts":[fact(x) for x in names]},
                    "1/D2":{"facts":[fact(x) for x in invalid if x != "Best award"]}})
        rows = run([stage(1, names[0], ["Mira Talven looked at source:31."],
                          [("source:31","new","Fact one."), ("source:32","new","Fact two.")])], mock)
        self.assertEqual([f["object"] for f in rows[0]["got"]], names[:5])
        for kind, body, _ in mock.calls:
            if kind == "D":
                self.assertEqual(set(body), {"conditions", "step_query", "document"})
                self.assertEqual(set(body["document"]), {"id", "sentences"})


    def test_d_query_is_static_and_includes_parallel_search_and_open(self):
        search = {"tool":"search","arguments":{"query":"Mira Talven studio"}}
        opening = {"tool":"open","arguments":{"docid":"source:44","offset":7}}
        other = ("source:44","new","Mira Talven created the device.")
        first = stage(1, search, ["Mira Talven seems likely."], [other])
        first["query"].append(opening)
        second = dict(first, after=[dict(id="N1",text="A different entity was considered.")])
        calls = []
        for step in (first, second):
            mock = Mock()
            run([stage(0,"Studio locations",["Vexa Norrel seems likely."]), step], mock)
            calls.append(next(body for kind,body,_ in mock.calls if kind == "D"))
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(set(calls[0]), {"conditions","step_query","document"})
        self.assertEqual(calls[0]["step_query"], {"searches":["Mira Talven studio"],
                                                  "opens":[{"doc":"source:44","offset":7}]})

    def test_t_only_reads_queries_and_normalizes_overlapping_repeat(self):
        def intent(ids, repeat=None):
            return dict(targets=[dict(object="Mira Talven", conditions=ids)], repeat_of=repeat)
        mock = Mock(T={"1/T":intent(["c1"]), "2/T":intent(["c1","c2"]),
                       "3/T":intent(["c1","A"],1), "4/T":intent(["A"],1),
                       "5/T":intent([],4), "6/T":intent([],5)})
        rows = run([stage(i, f"Mira Talven phrase {i}") for i in range(1,7)], mock)
        self.assertEqual([r["intent"]["repeat_of"] for r in rows], [None,None,2,None,None,5])
        for kind, body, _ in mock.calls:
            if kind == "T":
                self.assertEqual(set(body), {"conditions","queries","prior"})
                self.assertTrue(all(set(row) == {"step","queries","targets"} for row in body["prior"]))
        self.assertTrue(all("premises" not in r["intent"] for r in rows))

    def test_old_only_with_reference_or_unheeded_mention_and_max_two(self):
        names = ("Mira Talven", "Rova Delmin", "Vexa Norrel")
        old = [(f"source:{i}", "new", f"{obj} met the criterion.") for i,obj in enumerate(names,1)]
        mock = Mock(D={f"1/D{i}":{"facts":[fact(obj)]} for i,obj in enumerate(names,1)} |
                      {"3/D4":{"facts":[fact("Dala Selvi")]}},
                    Q={"1/Q":delta(reactions=[reaction(f"E{i}","没提") for i in range(1,4)]),
                       "3/Q":delta(reactions=[reaction("E2","采纳","N1")])})
        returned = [(doc,"old",text) for doc,_,text in old]
        rows = run([stage(1,"device",["Mira Talven and Rova Delmin and Vexa Norrel."],old),
                    stage(2,"device timing",["Mira Talven was considered."],returned),
                    stage(3,"device origin",["Mira Talven and Rova Delmin and Vexa Norrel. Dala Selvi was found."],
                          returned+[("source:4","new","Dala Selvi met the criterion.")]),
                    stage(4,"device research",["See source:1."],returned)], mock)
        self.assertEqual([f["object"] for f in rows[1]["evidence"]], ["Mira Talven"])
        self.assertEqual([f["priority"] for f in rows[2]["evidence"]], [1,2,2])
        self.assertEqual(rows[2]["evidence"][0]["object"], "Dala Selvi")
        self.assertEqual(rows[3]["evidence"], [])

    def test_old_mention_without_unheeded_requires_explicit_doc(self):
        mock = Mock(D={"1/D1":{"facts":[fact("Mira Talven")]}}, T={"1/T":target("Mira Talven")})
        old = [("source:31","old","Mira Talven created it.")]
        rows = run([stage(1,"Mira Talven",docs=[("source:31","new",old[0][2])]),
                    stage(2,"device",["Mira Talven was considered."],old),
                    stage(3,"device",["Read source:31 again."],old)],mock)
        self.assertEqual(rows[1]["evidence"], [])
        self.assertEqual(len(rows[2]["evidence"]), 1)

    def test_three_q_labels_hard_denial_and_verified_exclusion_do_not_conflict(self):
        obj = "Mira Talven"
        declared = dict(object=obj,condition="c1",said_in="N1",explicit_abandon=False)
        mock = Mock(T={"1/T":target(obj)}, D={"1/D1":{"facts":[fact(obj,links=(("c1","否定"),))]},
                       "2/D1":{"facts":[fact(obj,links=(("c2","否定"),))]}},
                    Q={"1/Q":delta(obj,[reaction("E1","发现冲突","N1")]),
                       "2/Q":delta(obj,[reaction("E1","否定","N1")], conflicts=[declared])},
                    V={"2/V1":{"actually_rejected":True,"verdict":"成立"}})
        rows = run([stage(1,obj,["Mira Talven is our answer despite the mismatch."],[("source:1","new","Mira Talven was ineligible.")]),
                    stage(2,obj,["Mira Talven is ruled out by the mismatch."],[("source:2","new","Mira Talven was ineligible.")])],mock)
        self.assertEqual(rows[0]["verified_q"]["audit"]["invalid_reaction"],1)
        self.assertEqual([c["source"] for c in rows[0]["ledger_after"]["conflicts"]], ["hard_denial"])
        self.assertIn("冲突解除", rows[1]["parsed"]["turn_types"])
        self.assertNotIn("冲突", rows[1]["parsed"]["turn_types"])
        self.assertIsNone(rows[1]["ledger_after"]["bet"])

    def test_v_false_rolls_back_and_receives_preceding_and_two_next_sentences(self):
        obj = "Mira Talven"
        mock = Mock(T={"1/T":target(obj),"2/T":target(obj)}, D={"2/D1":{"facts":[fact(obj)]}},
                    Q={"1/Q":delta(obj),"2/Q":delta(reactions=[reaction("E1","否定","N2")])},
                    V={"2/V1":{"actually_rejected":False,"verdict":"成立"}})
        rows = run([stage(1,obj,["Mira Talven fits."]),
                    stage(2,obj,["Mira Talven is still the best fit.","One source seems inconsistent.",
                                 "That is a different person.","Mira Talven still fits.","Next clue."],
                          [("source:1","new","Mira Talven fits.")])], mock)
        self.assertEqual(rows[1]["ledger_after"]["bet"],obj)
        self.assertEqual(rows[1]["ledger_after"]["rejected"],[])
        self.assertEqual(rows[1]["audit"]["v_rolled_back"],1)
        self.assertNotIn("否定",rows[1]["parsed"]["turn_types"])
        vbody = next(body for kind,body,_ in mock.calls if kind == "V")
        self.assertEqual([r["id"] for r in vbody["context"]],["N1","N2","N3","N4"])


if __name__ == "__main__":
    unittest.main()
