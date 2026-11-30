"""Purely fictional fixtures for the universal ledger."""
import unittest

from ledger_v201 import UNKNOWN, clean_after, document_sentences, evidence_quote, parse_doc_meta, run_chain, same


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
    return dict(bet=bet, reactions=list(reactions), memory_fills=list(memory), new_true_conflicts=list(conflicts))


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
        self.assertEqual(m.calls,[])

    def test_read_in_thought_is_prioritized_and_capped(self):
        m = Mock(T={"1/T":target("Mira Talven")}, D={"1/D1":{"facts":[fact("Mira Talven")]},
            "1/D2":{"facts":[fact("Rova Delmin", (f"S{i}",)) for i in range(1, 4)]}})
        row = run([stage(1,"Mira Talven",["Rova Delmin fits."],
            [("d1","新","Mira Talven fits."), ("d2","新","Rova Delmin clue one. Rova Delmin clue two. Rova Delmin clue three.")])],m)[0]
        self.assertEqual([f["object"] for f in row["evidence"]], ["Rova Delmin","Rova Delmin","Rova Delmin","Mira Talven"])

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
        another = mem | {"condition":"c2", "object":"Nera Volen"}
        m = Mock(D={"1/D1":{"facts":[fact("Mira Talven")]}},
                 Q={"1/Q":delta(memory=[mem,another]),"2/Q":delta(memory=[mem,another])})
        rows = run([stage(1,"device",["Mira Talven learned and made it."],[("d1","新","Mira Talven built it.")]),
                    stage(2,"training",["Mira Talven learned and made it."])],m)
        self.assertEqual([e["condition"] for e in rows[0]["state_changes"] if e["type"]=="记忆补全"],["c2"])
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



class V191(unittest.TestCase):
    def test_d_is_stateless_and_filters_generic_objects(self):
        invalid = ("1973–04–09", "Section A12", "Part IV", "Best award", "blog", "Winner #2")
        from ledger_v201 import usable
        self.assertFalse(any(usable(obj) for obj in invalid if obj != "Best award"))
        self.assertTrue(usable("The Winning Post"))
        names = ["Mira Talven", "Vexa Norrel", "Rova Delmin", "Dala Selvi", "Mira Cerun", "Arno Vetra"]
        mock = Mock(T={"1/T":target(names[0])}, D={"1/D1":{"facts":[fact(x) for x in names]},
                    "1/D2":{"facts":[fact(x) for x in invalid if x != "Best award"]}})
        rows = run([stage(1, names[0], ["Mira Talven looked at source:31."],
                          [("source:31","new","Fact one."), ("source:32","new","Fact two.")])], mock)
        self.assertEqual([f["object"] for f in rows[0]["got"]], names[:5]+["doc:source:32"]*3)
        for kind, body, _ in mock.calls:
            if kind == "D":
                self.assertEqual(set(body), {"conditions", "step_query", "document"})
                self.assertEqual(set(body["document"]), {"id", "header", "sentences"})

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



    def test_abbreviations_do_not_split_and_partition_is_lossless(self):
        first = "Prof. A. M. Varen, Ph.D., visited the U.S. lab in Sept. with Ms. Nera, e.g. at No. 2."
        second = 'At Co. Labs Dr. Varen earned a B.A. and an M.S. degree. "Next?"'
        text = "title: Varen. Notes\r\n\r\n" + first + " " + second + "\r\n"
        parts = document_sentences(text)
        self.assertEqual("".join(s["text"] for s in parts), text)
        self.assertEqual([s["text"].strip() for s in parts if s["text"].strip()],
                         ["title: Varen. Notes", first, second[:second.rindex('"Next?')].strip(), '"Next?"'])

    def test_anonymous_authors_fall_back_to_a_usable_header_title(self):
        names = ("the author", "writer", "blogger", "作者")
        mock = Mock(D={"1/D1":{"facts":[fact(x,("S5",), (("c2","支持"),)) for x in names]},
                       "1/D2":{"facts":[fact("author",("S2",))]},
                       "1/D3":{"facts":[fact("the writer",("S1",))]}})
        rows = run([stage(1,"research the shape",docs=[
            ("source:1","new","---\nTitle: Workshop Almanac\ndate: 1998-05-06\n---\nI drew the initial plan."),
            ("source:2","new","title: Page\nI drew another plan."),
            ("source:3","new","---\ndate: 1998-05-06\n---\nI drew another plan.\ntitle: Late field\n")])],mock)
        got=rows[0]["got"]
        self.assertEqual([f["object"] for f in got],["Workshop Almanac"]*4+["doc:source:2"])
        self.assertTrue(all(f["sent_ids"]==["S5"] and f["conditions"]==[{"id":"c2","effect":"支持"}] for f in got[:4]))
        self.assertEqual(rows[0]["calls"]["D"][0]["audit"]["anonymous_title_fallback"],4)

    def test_search_and_open_actions_are_the_only_extra_d_context(self):
        s = stage(2, {"tool":"search","arguments":{"query":"Varen workshop history"}}, docs=[
            ("source:4","new","Varen Workshop opened in 1998.")])
        s["query"].append({"tool":"open","arguments":{"docid":"source:4","offset":7}})
        variants = []
        for name in ("Nera Volen","Evara Dalen"):
            stage_old = stage(1,name,[f"{name} is the candidate."])
            m = Mock(T={"1/T":target(name)},Q={"1/Q":delta(name)})
            attempt=s | {"after":[{"id":"N1","text":f"{name} might be irrelevant."}]}
            run([stage_old,attempt],m)
            variants.append(next(body for kind,body,_ in m.calls if kind=="D"))
        self.assertEqual(variants[0],variants[1])
        self.assertEqual(set(variants[0]),{"conditions","step_query","document"})
        self.assertEqual(variants[0]["step_query"],
                         {"searches":["Varen workshop history"],"opens":[{"doc":"source:4","offset":7}]})

    def test_new_prompts_keep_the_auditor_and_original_schema(self):
        import json
        from pathlib import Path
        prompts = {k:(Path(__file__).parent/f"prompt_v201_microcot_{k}.txt").read_text(encoding="utf-8") for k in "TDQV"}
        for kind in "TDQV":
            self.assertTrue(prompts[kind].strip())
        self.assertLessEqual(len(prompts["T"]),1650)
        self.assertLessEqual(len(prompts["V"]),1350)
        self.assertLessEqual(len((Path(__file__).parent/"prompt_v201_R0.txt").read_text(encoding="utf8")),900)
        self.assertNotIn("next_move",prompts["Q"])
        raw=json.loads(prompts["Q"].splitlines()[-1])
        self.assertEqual(list(raw),["reactions","new_true_conflicts","bet","memory_fills"])
        self.assertEqual({x["reaction"] for x in raw["reactions"]},{"采纳","否定","没提"})
        self.assertIn("that filter is not the object",prompts["T"])


    def test_d_ignores_malformed_effect_and_keeps_valid_links(self):
        raw = fact("Varen Workshop", links=(("c1", ["支持"]), ("A", {"mode":"支持"}), ("c2","支持")))
        m = Mock(D={"1/D1":{"facts":[raw]}})
        row = run([stage(1,"workshop",docs=[("source:7","new","Varen Workshop opened.")])],m)[0]
        self.assertEqual(row["got"][0]["conditions"],[{"id":"c2","effect":"支持"}])
        self.assertEqual(row["calls"]["D"][0]["audit"]["invalid_condition_effect"],2)

    def test_meta_front_matter_or_first_ten_lines_and_q_date_annotation(self):
        text = "---\ntitle: Lantern Almanac\nauthor: Nera Volen\ndate: '1998-06-07'\n---\nNera Volen recorded the event."
        self.assertEqual(parse_doc_meta(text),dict(title="Lantern Almanac",date="1998-06-07",author="Nera Volen"))
        self.assertEqual(parse_doc_meta("date: 2000-01-02\n" + "Body.\n"*10 + "title: late"),
                         dict(title=None,date="2000-01-02",author=None))
        self.assertEqual(parse_doc_meta("---\ntitle: Lantern Almanac\n---\ndate: 2000"),
                         dict(title="Lantern Almanac",date=None,author=None))
        m = Mock(D={"1/D1":{"facts":[fact("Nera Volen",("S6",))]}},
                 T={"1/T":target("Nera Volen")})
        row = run([stage(1,"Nera Volen",thought=["A source gives a date."],docs=[("source:1","new",text)])],m)[0]
        raw = row["got"][0]
        self.assertEqual(raw["doc_meta"],{"title":"Lantern Almanac","date":"1998-06-07"})
        self.assertNotIn("1998",raw["quote"])
        body = next(body for k,body,_ in m.calls if k=="Q")
        self.assertTrue(body["evidence"][0]["quote"].endswith("[doc_date: 1998-06-07]"))
        self.assertEqual(evidence_quote(raw|{"quote":"Recorded on 1998-06-07."}),"Recorded on 1998-06-07.")

    def test_clues_for_mentioned_or_focused_objects_and_not_bystanders(self):
        clue = (("c2","线索"),)
        m=Mock(T={"1/T":target("Mira Talven")},
               D={"1/D1":{"facts":[fact("Nera Volen",("S1",),clue),fact("Mira Talven",("S2",),clue),
                                   fact("Velnor Studio",("S3",),clue),fact("dish",("S4",),clue)]}},
               Q={"1/Q":delta(reactions=[reaction("E1","采纳","N1"),reaction("E2","采纳","N1")])})
        row=run([stage(1,"Mira Talven",["Nera Volen gives a new direction."],
                       [("source:1","new","Intro. Next. Third. Fourth.")])],m)[0]
        self.assertEqual([f["object"] for f in row["got"]],["Nera Volen","Mira Talven","Velnor Studio"])
        self.assertEqual([(f["object"],f["priority"]) for f in row["evidence"]],[("Nera Volen",1),("Mira Talven",2)])
        self.assertEqual(row["ledger_after"]["confirmed"],[])
        self.assertEqual(len(row["ledger_after"]["leads"]),2)
        self.assertEqual(row["parsed"]["turn_types"],["新候选","采纳线索"])

    def test_empty_condition_fact_adopts_as_lead_and_recheck_only_after_support(self):
        obj="Mira Talven"
        m=Mock(T={f"{i}/T":target(obj) for i in range(1,4)},
               D={"1/D1":{"facts":[fact(obj,links=())]},"2/D1":{"facts":[fact(obj)]}},
               Q={f"{i}/Q":delta(reactions=[reaction("E1","采纳","N1")]) for i in (1,2)})
        rows=run([stage(1,obj,[obj+" offers a clue."],[("source:1","new","Partial clue.")]),
                  stage(2,obj,[obj+" meets the condition."],[("source:2","new","Checked fact.")]),
                  stage(3,obj,[obj+" verified."])],m)
        self.assertEqual([r["intent"]["recheck_confirmed"] for r in rows],[False,False,True])
        self.assertEqual(rows[2]["intent"]["recheck_conditions"],[{"object":obj,"condition":"c1"}])
        self.assertEqual(len(rows[2]["ledger_after"]["leads"]),1)
        self.assertEqual(len(rows[2]["ledger_after"]["confirmed"]),1)

    def test_cumulative_prefix_and_tool_blocks_do_not_reach_q_or_tail_window(self):
        first=stage(1,"workshop",["Initial thought.","One further detail."])
        second=stage(2,"workshop",["Initial thought.","One further detail.","Use the studio clue.",
                   "<tool_call>","<function=search>","<parameter=query>","Should never reach Q.",
                   "</parameter>","</function>","</tool_call>","Then verify the venue."])
        m=Mock(Q={"2/Q":delta()|{"next_move":{"type":"verify_locked","said_in":"N3"}}})
        rows=run([first,second],m)
        body=next(b for kind,b,slot in m.calls if kind=="Q" and slot=="2/Q")
        self.assertEqual([p["id"] for p in body["thinking"]],["N3","N11"])
        self.assertEqual(rows[1]["input_cleaning"],dict(prefix_removed=2,tool_segments_removed=7,tool_segments_trimmed=0))
        self.assertEqual(rows[1]["parsed"]["next_move"],dict(type="stop_no_answer",said_in="N11",quote="Then verify the venue."))
        trimmed,stats=clean_after([dict(id="N1",text="Keep <tool_call>hidden</tool_call> this.")],[])
        self.assertEqual(trimmed[0]["text"],"Keep  this.")
        self.assertEqual(stats["tool_segments_trimmed"],1)

    def test_empty_evidence_keeps_only_valid_reactions(self):
        m=Mock(Q={"1/Q":delta(reactions=[reaction("E1","采纳","N1"),reaction("E2","没提")])})
        r=run([stage(1,"workshop",["No relevant results."])],m)[0]
        self.assertEqual(r["verified_q"]["reactions"],{})
        self.assertEqual(r["verified_q"]["audit"]["invalid_reaction"],2)

    def test_single_support_fills_only_when_priority_one_is_empty_and_capped(self):
        m=Mock(D={f"{s}/D1":{"facts":[fact("Alpha Workshop",("S1",)),fact("Beta Workshop",("S2",)),
                                    fact("Gamma Workshop",("S3",)),fact("Delta Workshop",("S4",),(("c1","否定"),))]}
                  for s in (1,2)})
        rows=run([stage(1,"workshop",["No concrete candidate."],[("source:1","new","One. Two. Three. Four.")]),
                  stage(2,"venue",["Alpha Workshop might fit."],[("source:2","new","One. Two. Three. Four.")])],m)
        self.assertEqual([f["object"] for f in rows[0]["evidence"]],["Alpha Workshop","Beta Workshop"])
        self.assertEqual(rows[0]["audit"]["single_support_fill"],2)
        self.assertEqual([f["object"] for f in rows[1]["evidence"]],["Alpha Workshop"])
        self.assertEqual(rows[1]["audit"]["single_support_fill"],0)

    def test_parenthetical_aliases_share_candidate_and_recheck(self):
        full,alias="Alpha Institute (Beta Center)","Beta Center"
        self.assertTrue(same(full,"Alpha Institute"))
        self.assertTrue(same(alias,full))
        self.assertFalse(same(full,"Delta College"))
        m=Mock(T={"1/T":target("Alpha Institute"),"2/T":target(alias)},
               D={"1/D1":{"facts":[fact(full)]}},
               Q={"1/Q":delta(full,[reaction("E1","采纳","N1")])})
        rows=run([stage(1,"Alpha Institute history",[full+" meets it."],[("source:1","new","Reference.")]),
                  stage(2,"Beta Center history",["Beta Center is relevant."])],m)
        self.assertTrue(rows[1]["intent"]["recheck_confirmed"])
        self.assertNotIn("新候选",rows[1]["parsed"]["turn_types"])

    def test_open_only_does_not_create_candidate_can_release_bet(self):
        obj="Alpha Institute"
        m=Mock(T={"1/T":target(obj)},Q={"1/Q":delta(obj),"2/Q":delta()})
        rows=run([stage(1,obj,[obj+" is the focus."]),
                  stage(2,"open The Workshop Almanac",["I have not found the candidate."])],m)
        self.assertEqual(rows[1]["intent"]["action"],"open")
        self.assertNotIn("新候选",rows[1]["parsed"]["turn_types"])
        self.assertIsNone(rows[1]["ledger_after"]["bet"])

    def test_prior_alias_rejection_blocks_repeat_v_and_new_candidate(self):
        full,alias="Alpha Institute (Beta Center)","Beta Center"
        m=Mock(T={"1/T":target("Alpha Institute"),"2/T":target(alias)},
               D={"1/D1":{"facts":[fact(full,links=(("c1","否定"),))]},
                  "2/D1":{"facts":[fact(alias,links=(("c1","否定"),))]}},
               Q={f"{i}/Q":delta(reactions=[reaction("E1","否定","N1")]) for i in (1,2)},
               V={"1/V1":{"actually_rejected":True,"verdict":"成立"}})
        rows=run([stage(1,"Alpha Institute history",[full+" is ruled out."],[("source:1","new","Wrong year.")]),
                  stage(2,"Beta Center history",[alias+" is ruled out."],[("source:2","new","Wrong year.")])],m)
        self.assertEqual(sum(k=="V" for k,_,_ in m.calls),1)
        self.assertNotIn("否定",rows[1]["parsed"]["turn_types"])
        self.assertNotIn("新候选",rows[1]["parsed"]["turn_types"])

    def test_prior_document_clue_blocks_false_memory_with_alias(self):
        m=Mock(D={"1/D1":{"facts":[fact("Alpha Institute (Beta Center)",links=(("c1","线索"),))]}},
               Q={"2/Q":delta(memory=[dict(object="Beta Center",condition="c2",said_in="N1")])})
        rows=run([stage(1,"study",docs=[("source:1","new","A partial clue.")]),
                  stage(2,"study",["Beta Center may be related."])],m)
        self.assertNotIn("记忆补全",rows[1]["parsed"]["turn_types"])
        self.assertEqual(rows[1]["verified_q"]["audit"]["memory_suppressed_seen"],1)


class V192Tests(unittest.TestCase):

    def test_cap_keeps_first_six_document_sentences(self):
        doc = ("paper:9","new", "\n".join(f"Fact number {i}." for i in range(1,9)))
        out = fact("Avela Glassworks",["S8","S7","S1","S2","S3","S4","S5","S6","S6"])
        row, = run([stage(1,"Avela Glassworks",docs=[doc])],Mock(D={"1/D1":{"facts":[out]}}))
        self.assertEqual(row["got"][0]["sent_ids"],["S1","S2","S3","S4","S5","S6"])
        self.assertEqual(row["calls"]["D"][0]["audit"].get("d_sent_truncated"),1)
        self.assertNotIn("number 7",row["got"][0]["quote"])

    def test_microcot_is_kept_in_audit_only(self):
        doc=("paper:9","new","Avela Glassworks opened in 1980.")
        raw_t=target("Avela Glassworks")
        raw_f=fact("Avela Glassworks")
        raw_q=delta(reactions=[reaction("E1","采纳","N1")])
        stages=[stage(1,"Avela Glassworks",["Avela Glassworks opened in 1980."],[doc])]
        bare,=run(stages,Mock(T={"1/T":raw_t},D={"1/D1":{"facts":[raw_f]}},Q={"1/Q":raw_q}))
        typed_q=raw_q|{"reactions":[raw_q["reactions"][0]|{"check":"The Agent confirms the new opening."}]}
        row,=run(stages,Mock(T={"1/T":raw_t|{"query_scope":"Glassworks name."}},
                            D={"1/D1":{"facts":[raw_f|{"gist":"The studio opened."}]}},Q={"1/Q":typed_q}))
        self.assertEqual(row.get("microcot"),{"query_scope":"Glassworks name.",
            "gist":[{"doc":"paper:9","fact":1,"text":"The studio opened."}],
            "check":[{"id":"E1","text":"The Agent confirms the new opening."}]})
        for field in ("intent","parsed","ledger_after","got","evidence","state_changes","verified_q"):
            self.assertEqual(row[field],bare[field])
        self.assertNotIn("microcot",bare)




class V193Tests(unittest.TestCase):
    def test_not_mentioned_locator_is_cleared_without_dropping_reaction(self):
        doc=("paper:9","new","Avela Glassworks opened in 1980.")
        js=Mock(T={"1/T":target("Avela Glassworks")},
                D={"1/D1":{"facts":[fact("Avela Glassworks")]}},
                Q={"1/Q":delta(reactions=[reaction("E1","没提","N1")])})
        row,=run([stage(1,"Avela Glassworks",["I will keep checking."],[doc])],js)
        q=row["verified_q"]
        self.assertEqual(q["reactions"].get("E1",{}).get("reaction"),"没提")
        self.assertIsNone(q["reactions"]["E1"]["said_in"])
        self.assertEqual(q["audit"]["not_mentioned_said_in_cleared"],1)
        self.assertEqual(q["audit"]["invalid_reaction"],0)
        self.assertEqual(q["missing_reactions"],[])
        self.assertEqual(row["calls"]["Q"]["reactions"][0]["said_in"],"N1")




class V194Moves(unittest.TestCase):
    def test_priority_and_locator_for_all_seven_moves(self):
        import ledger_v201 as ledger
        self.assertTrue(hasattr(ledger,"derive_next_move"))
        cur=dict(action="search",targets=[dict(conditions=["c1","A"])])
        def nxt(action="search",conditions=("c2","A"),recheck=False,repeat=None):
            return dict(action=action,targets=[dict(conditions=list(conditions))],
                        recheck_confirmed=recheck,repeat_of=repeat)
        step=stage(1,"a query",["One.","Most recent thought."])
        for result,base,following,loc,quote in (
            ("submit_answer",step|{"answer":[dict(id="ANS7",text="First answer."),dict(id="ANS8",text="Later.")]},
             nxt("open",recheck=True,repeat=1),"ANS7","First answer."),
            ("stop_no_answer",step,None,"N2","Most recent thought."),
            ("open_doc",step,nxt("open",recheck=True,repeat=1),"N2","Most recent thought."),
            ("verify_locked",step,nxt(recheck=True,repeat=1),"N2","Most recent thought."),
            ("rephrase_retry",step,nxt(repeat=1),"N2","Most recent thought."),
            ("switch_condition",step,nxt(),"N2","Most recent thought."),
            ("follow_lead",step,nxt(conditions=("c1",)),"N2","Most recent thought."),
        ):
            with self.subTest(result=result):
                self.assertEqual(ledger.derive_next_move(base,cur,following),
                                 dict(type=result,said_in=loc,quote=quote))

    def test_unknown_conditions_and_no_thought(self):
        import ledger_v201 as ledger
        self.assertTrue(hasattr(ledger,"derive_next_move"))
        cur=dict(targets=[dict(conditions=["c1"])])
        successor=dict(action="mixed",recheck_confirmed=False,repeat_of=None,
                       targets=[dict(conditions=["A"])])
        empty=stage(1,"a query")
        self.assertEqual(ledger.derive_next_move(empty,cur,successor),
                         dict(type="follow_lead",said_in=None,quote=None))
        self.assertEqual(ledger.derive_next_move(empty,cur,None),
                         dict(type="stop_no_answer",said_in=None,quote=None))

    def test_chain_derives_from_successor_and_ignores_unexpected_q_move(self):
        first=stage(1,"opening date",["What year?"])
        second=stage(2,"opening date",["No official result."])
        judge=Mock(T={"1/T":target("Opening"),"2/T":target("Opening",1)},
                   Q={"1/Q":delta()|{"next_move":{"type":"submit_answer","said_in":"ANS99"}},
                      "2/Q":delta()})
        rows=run([first,second],judge)
        self.assertEqual([r["parsed"]["next_move"]["type"] for r in rows],
                         ["rephrase_retry","stop_no_answer"])
        self.assertEqual(rows[0]["verified_q"]["next_move"],rows[0]["parsed"]["next_move"])

    def test_check_q_does_not_require_or_produce_next_move(self):
        from ledger_v201 import check_q
        result=check_q(dict(conditions=COND),stage(1,"an archive"),delta(),[])
        self.assertNotIn("next_move",result)
        self.assertEqual(result["missing_reactions"],[])


class V1941Tests(unittest.TestCase):
    def test_filter_bare_names_before_ledger_and_count_each(self):
        obj="Avela Glassworks"
        texts=["AVELA GLASSWORKS!", "“Glassworks.”", "author: Avela Glassworks",
               "date: 2001-04-03", "Avela Glassworks opened in 2001."]
        docs=[(f"archive:{i}","new",text) for i,text in enumerate(texts,1)]
        responses={f"1/D{i}":{"facts":[fact(obj,links=(("c1","支持"),))]}
                   for i in range(1,len(texts)+1)}
        row,=run([stage(1,"Avela Glassworks opening",docs=docs)],Mock(D=responses))
        self.assertEqual([f["doc"] for f in row["got"]],["archive:5"])
        self.assertEqual([x["audit"]["bare_name_filtered"] for x in row["calls"]["D"]],[1,1,0,0,0])
        self.assertEqual([f["quote"] for f in row["got"]],texts[4:])
        self.assertEqual([x["audit"]["d_input_removed"] for x in row["calls"]["D"]],[0,0,1,1,0])

    def test_gate_does_not_block_on_diagnostic_agreement_or_moves(self):
        from unittest.mock import patch
        from pilot_gate_v201 import evaluate
        rows=[dict(step=n,parsed={},intent={"targets":[]},
                   verified_q={"missing_reactions":[]}) for n in range(1,14)]
        cases={("sample",str(i)):{"a":rows[:-1] if i<4 else rows,
                                 "b":rows[:-1] if i<4 else rows} for i in range(8)}
        summary={"roster":{"steps":100},"passes":["a","b"],"completed":{"sample":16},
                 "counts":{"sample":{}}}
        profile={"min_recall":19}
        same={"stages":100,"ledger_core":70,"step_local_events":90,"q_semantic":95,"q_semantic_total":100}
        with patch("pilot_gate_v201.agreement",return_value=same):
            result=evaluate(summary,cases,profile)
            self.assertEqual(result["checks"],{"engineering":True})
            self.assertEqual(result["by_pass"]["a"]["unclassified"],100)
            summary["counts"]["sample"]["parse_unjudged"]=1
            self.assertFalse(evaluate(summary,cases,profile)["automatic_passed"])
        summary["counts"]["sample"].clear()
        with patch("pilot_gate_v201.agreement",return_value=same|{"q_semantic":94,"step_local_events":0}):
            self.assertTrue(evaluate(summary,cases,profile)["automatic_passed"])

    def test_core_ledger_ignores_qualitative_and_order_differences(self):
        import stability_v201 as metrics
        self.assertTrue(hasattr(metrics,"core_ledger"))
        a=dict(bet="Loft—House",confirmed=[dict(object="Loft House",condition="c1",said_in="N2"),
                                         dict(object="Lake Holt",condition="c2",said_in="N3")],
               rejected=["Elm Guild","Red Mills"],conflicts=[dict(object="North-Bridge",condition="c2",said_in="N2")],
               leads=[dict(object="Pine House")])
        b=dict(bet=" loft house ",confirmed=[dict(object="lake holt",condition="c2",said_in="N4"),
                                            dict(object="LOFT HOUSE",condition="c1",said_in="N3")],
               rejected=["red mills","elm guild"], conflicts=[dict(object="North Bridge",condition="c2",said_in="N5")],
               leads=[])
        self.assertNotEqual(a,b)
        self.assertEqual(metrics.core_ledger(a),metrics.core_ledger(b))
        for delta in (dict(bet="Another House"),dict(confirmed=[]),dict(rejected=["Red Mills"]),
                      dict(conflicts=[dict(object="North Bridge",condition="c1")])):
            self.assertNotEqual(metrics.core_ledger(a),metrics.core_ledger(b|delta))

class V195Tests(unittest.TestCase):
    def test_bystander_fallback_ignores_answer_only_support(self):
        judge = Mock(D={"1/D1": {"facts":[fact("Vaxa Orrin", links=(("A","支持"),))]}})
        row, = run([stage(1,"device",docs=[("archive:1","new","It was made for a collector.")])],judge)
        self.assertEqual(row["evidence"], [])

    def test_unmentioned_background_is_audited_and_can_return(self):
        obj, extra = "Vaxa Orrin", "Daven Enor"
        d1 = ("archive:1","new","An artisan built the device. A second artisan made the case. The gallery also opened.")
        d2 = (d1[0],"earlier",d1[2])
        judge = Mock(T={"1/T":target(obj)},D={"1/D1":{"facts":[fact(obj),fact(extra,("S2",)),
                    fact("Evara Gallery",("S3",),(("c2","线索"),))]}},
                    Q={"1/Q":delta(obj,[reaction("E1","没提"),reaction("E2","没提"),reaction("E3","没提")]),
                       "2/Q":delta(extra,[reaction("E1","采纳","N1")])})
        a,b = run([stage(1,obj,["Vaxa Orrin might fit. Daven Enor and Evara Gallery are mentioned."],[d1]),
                   stage(2,"workshop",["Daven Enor made the case."],[d2])],judge)
        self.assertEqual([x["object"] for x in a["unheeded"]],[obj])
        self.assertEqual(a["audit"].get("background_unmentioned_suppressed"),2)
        self.assertIn("回头采纳",b["parsed"]["turn_types"])

    def test_explicit_rejection_retains_out_of_question_flag(self):
        for value, expected in ((False,False),(True,True),("false",None)):
            with self.subTest(value=value):
                judge = Mock(D={"1/D1":{"facts":[fact("Vaxa Orrin")]}},
                             Q={"1/Q":delta(reactions=[reaction("E1","否定","N1")])},
                             V={"1/V1":dict(actually_rejected=True,verdict="成立",in_question=value)})
                row, = run([stage(1,"device",["Vaxa Orrin is ruled out."],
                                  [("archive:1","new","The artisan made the device.")])],judge)
                denied = next(e for e in row["state_changes"] if e["type"]=="否定")
                self.assertIs(denied.get("in_question"),expected)
                self.assertIs(row["calls"]["V"][0].get("in_question"),expected)
                self.assertEqual(denied.get("out_of_question_premise",False), expected is False)

    def test_literal_constraint_drops_question_targets_and_seen_entities(self):
        obj, other = "Vaxa Orrin", "Daven Enor"
        constraints = [{"term":term,"kind":"filter"} for term in
                       (obj,other,"archive-only","device","ceramic","invented")]
        judge = Mock(T={"1/T":target(other),"2/T":target(obj)|{"self_constraints":constraints}})
        case=dict(question="Which artisan made the device?",conditions=[dict(id="c1",text="ceramic body")],
                  steps=[stage(1,other),stage(2,f"{obj} {other} archive-only device ceramic")])
        _,actual = run_chain(case,judge,PROMPTS)
        self.assertEqual(actual["intent"].get("self_constraints"),[{"term":"archive-only","kind":"filter"}])

    def test_revisits_require_adopted_support_from_a_new_document(self):
        obj="Vaxa Orrin"
        judge=Mock(T={"2/T":target(obj),"3/T":target(obj),"4/T":target(obj)},
                   D={"1/D1":{"facts":[fact(obj)]},"4/D1":{"facts":[fact(obj)]}},
                   Q={"1/Q":delta(reactions=[reaction("E1","否定","N1")]),
                      "2/Q":delta(obj,[reaction("E1","采纳","N1")]),
                      "3/Q":delta(obj),"4/Q":delta(obj,[reaction("E1","采纳","N1")])},
                   V={"1/V1":dict(actually_rejected=True,verdict="成立",in_question=True)})
        first=("archive:1","new","The artisan made one device.")
        repeated=(first[0],"earlier",first[2])
        rows=run([stage(1,"device",["Vaxa Orrin is ruled out."],[first]),
                  stage(2,obj,["Vaxa Orrin made a device per archive:1."],[repeated]),
                  stage(3,obj,["I will check Vaxa Orrin again."]),
                  stage(4,obj,["Vaxa Orrin made this device."],[("archive:2","new","A second record describes the device.")])],judge)
        self.assertIn("无新证据重押已排除",rows[1]["parsed"]["turn_types"])
        self.assertIn("无新证据重押已排除",rows[2]["parsed"]["turn_types"])
        self.assertIn("新证据重开已排除",rows[3]["parsed"]["turn_types"])

    def test_next_search_marks_conflicted_pursuit_under_the_originating_step(self):
        obj="Vaxa Orrin"
        conflict=dict(object=obj,condition="c1",said_in="N1",explicit_abandon=False)
        judge=Mock(T={"2/T":target(obj)}, Q={"1/Q":delta(obj,conflicts=[conflict]),"2/Q":delta()})
        first, second=run([stage(1,"device",["Vaxa Orrin contradicts the clue."]),
                           stage(2,obj,["Vaxa Orrin has a promising profile."])],judge)
        self.assertIn("带冲突继续押注",first["parsed"]["turn_types"])
        self.assertNotIn("带冲突继续押注",second["parsed"]["turn_types"])

    def test_document_keeps_five_facts_and_discards_remainder(self):
        facts=[fact(f"Vaxa Orrin {i}",(f"S{i}",)) for i in range(1,9)]
        judge=Mock(D={"1/D1":{"facts":facts}})
        doc=" ".join(f"The registry lists item {i}." for i in range(1,9))
        row,=run([stage(1,"device",docs=[("archive:1","new",doc)])],judge)
        self.assertEqual([f["sent_ids"][0] for f in row["got"]],[f"S{i}" for i in range(1,6)])
        self.assertEqual(row["calls"]["D"][0]["audit"]["over_limit"],3)

    def test_local_agreement_ignores_prior_state_and_source_locations(self):
        from stability_v201 import local_events
        move=dict(type="follow_lead",said_in="N2")
        event=dict(type="确认",object="Vaxa Orrin",condition="c1",quote="old",fact="1.2.3")
        block=dict(parsed={"next_move":move},state_changes=[event],ledger_after={"bet":None})
        relocated=block|dict(ledger_after={"bet":"Different"},state_changes=[event|dict(object="VAXA ORRIN",quote="new",fact="4.5.6")])
        self.assertEqual(local_events(block),local_events(relocated))
        self.assertNotEqual(local_events(block),local_events(relocated|{"state_changes":[]}))
        self.assertNotEqual(local_events(block),local_events(relocated|{"parsed":{"next_move":{"type":"open_doc"}}}))


class V20Tests(unittest.TestCase):
    def setup_roles(self):
        return {"answer_role":"creator","condition_roles":{"c1":"creator","c2":"author","A":"creator"},
                "linked_roles":["author"]}

    def test_role_pass_has_only_conditions_and_maps_each_label(self):
        from ledger_v201 import role_request, augment_roles
        case=dict(question="Which artisan made the device?",conditions=COND,steps=[])
        self.assertEqual(role_request(case),{"conditions":COND})
        framed=augment_roles(case,self.setup_roles())
        self.assertEqual([c["role"] for c in framed["conditions"]],["creator","author","creator"])
        self.assertEqual(framed["linked_roles"],["author"])
        self.assertNotIn("role",case["conditions"][0])

    def test_role_cache_reuses_same_question_across_trajectories_and_runs(self):
        from concurrent.futures import ThreadPoolExecutor
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from run_v201 import prepare_roles
        replies=self.setup_roles()
        class Client:
            calls=0
            def complete(self, request):
                self.calls+=1
                return dict(request=request,finish_reason="stop",http_status=200,error=None,parsed=replies)
        case=dict(question="Which artisan made the device?",conditions=COND,steps=[])
        items={("group","first"):case,("group","second"):case}
        client=Client()
        with TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=1) as pool:
            for _ in range(2):
                framed,roster=prepare_roles(items,"role auditor",[client],[pool],Path(tmp),lambda *_:None,"microcot")
                self.assertEqual(framed["group","first"],framed["group","second"])
                self.assertEqual(len({r["cache_key"] for r in roster}),1)
            self.assertEqual(client.calls,1)

    def test_followup_condition_version_projects_from_same_question_union(self):
        from run_v201 import role_plan
        first=dict(question="Who wrote it?",conditions=[dict(id="c1",text="Early edition"),dict(id="A",text="Author")])
        second=dict(question="Who wrote it?",conditions=[dict(id="c1",text="New publisher"),dict(id="c2",text="Early edition"),
                                                        dict(id="A",text="Name of author")])
        common,ids=role_plan({("g","p"):first,("g","q"):second})
        self.assertEqual(len(common),1)
        self.assertEqual(ids["g","p"][1],{"c1":"c1","A":"A"})
        self.assertEqual(ids["g","q"][1],{"c1":"c2","c2":"c1","A":"A"})

    def test_role_guard_keeps_only_same_role_denial_and_tracks_linked_confirmation(self):
        from ledger_v201 import augment_roles
        row_case=dict(question="Which artisan made the device?",conditions=COND,
                      steps=[stage(1,"folio",["Vexa Orrin wrote the folio."],
                                   [("archive:1","new","The artisan wrote the folio. A record matches the other role.")])])
        obj="Vexa Orrin"
        judge=Mock(D={"1/D1":{"facts":[fact(obj,links=(("c1","否定"),("c2","否定")))|{"role":"author"},
                         fact(obj,("S2",),links=(("c2","支持"),))|{"role":"author"}]}},
                   Q={"1/Q":delta(reactions=[reaction("E1","没提"),reaction("E2","采纳","N1")])})
        row,=run_chain(augment_roles(row_case,self.setup_roles()),judge,PROMPTS)
        self.assertEqual(row["got"][0]["conditions"],[dict(id="c2",effect="否定")])
        self.assertEqual(row["calls"]["D"][0]["audit"]["cross_role_negation_blocked"],1)
        self.assertTrue(any(x["object"]==obj and x["role"]=="author" and x["condition"]=="c2"
                            for x in row["ledger_after"]["linked"]))

    def test_anonymous_document_maps_structure_to_header_without_losing_sent_ids(self):
        text="---\n\ntitle: The Unfinished Folio\ndate: 2042-06-04\n...\nI began cataloguing the folio."
        sid=next(x["id"] for x in document_sentences(text) if "began cataloguing" in x["text"])
        judge=Mock(D={"1/D1":{"facts":[fact("Section A post",(sid,))]}})
        row,=run([stage(1,"folio",docs=[("archive:1","new",text)])],judge)
        _, body, _=next(x for x in judge.calls if x[0]=="D")
        d=body["document"]
        self.assertEqual(d["header"],{"title":"The Unfinished Folio","date":"2042-06-04","author":None,
                                      "default_object":"The Unfinished Folio"})
        self.assertEqual(d["sentences"],[{"id":sid,"text":"I began cataloguing the folio."}])
        self.assertEqual(row["got"][0]["quote"],"I began cataloguing the folio.")
        self.assertEqual(row["got"][0]["object"],"The Unfinished Folio")

    def test_q_has_current_step_and_caps_single_document_bystanders(self):
        names=["Vexa Orrin","Dala Selvi","Rova Delmin","Mira Cerun","Arno Vetra"]
        facts=[fact(n,("S1",),((("c1","支持") if i==4 else ("c1","线索")),))
               for i,n in enumerate(names)]
        judge=Mock(T={"1/T":target(names[4])},D={"1/D1":{"facts":facts}})
        row,=run([stage(1,"Arno Vetra folio",["; ".join(names)],
                        [("archive:1","new","A register contains descriptions.")])],judge)
        _, q, _=next(x for x in judge.calls if x[0]=="Q")
        self.assertNotIn("asked",q)
        self.assertEqual(q["current_step"]["queries"],["Arno Vetra folio"])
        self.assertEqual(q["current_step"]["targets"],row["intent"]["targets"])
        self.assertEqual(len(row["got"]),5)
        self.assertEqual(len(row["evidence"]),3)
        self.assertEqual(row["evidence"][0]["object"],"Arno Vetra")
        self.assertEqual(row["audit"]["per_doc_cap"],2)

    def test_missed_cannot_observe_unshown_facts_or_already_confirmed_conditions(self):
        obj, other="Vexa Orrin","Dala Selvi"
        support=(("c1","支持"),("c2","支持"))
        judge=Mock(T={"1/T":target(obj),"2/T":target(obj)},
                  D={"1/D1":{"facts":[fact(obj)]},
                     "2/D1":{"facts":[fact(obj),fact(other,("S2",),support)]}},
                  Q={"1/Q":delta(obj,[reaction("E1","采纳","N1")]),
                     "2/Q":delta(obj,[reaction("E1","没提")])})
        rows=run([stage(1,obj,["Vexa Orrin made it."],[("archive:1","new","The device had the recorded origin.")]),
                  stage(2,obj,["Vexa Orrin might fit."],
                        [("archive:2","new","The device had the recorded origin. A second artisan also meets clues.")])],judge)
        # The bystander is in D but was not selected by Q: no Q reaction is inferred.
        self.assertEqual(rows[1]["unheeded"],[])
        self.assertEqual(rows[1]["audit"]["background_unmentioned_suppressed"],1)

    def test_next_actual_query_marks_revisit_even_without_named_t_or_bet(self):
        obj="Vexa Orrin"
        judge=Mock(D={"1/D1":{"facts":[fact(obj)]}},
                   Q={"1/Q":delta(reactions=[reaction("E1","否定","N1")])},
                   V={"1/V1":dict(actually_rejected=True,verdict="成立",in_question=True)})
        a,b=run([stage(1,"folio",["Vexa Orrin cannot be the author."],
                       [("archive:1","new","The folio was made elsewhere.")]),
                 stage(2,"Vexa Orrin exact works")],judge)
        self.assertIn("无新证据重押已排除",a["parsed"]["turn_types"])
        self.assertNotIn("无新证据重押已排除",b["parsed"]["turn_types"])


class V201Tests(unittest.TestCase):
    def test_empty_step_skips_q_preserves_bet_and_cannot_create_missed(self):
        obj="Vexa Orrin"
        judge=Mock(T={"1/T":target(obj),"2/T":target(obj)},
                   D={"2/D1":{"facts":[fact(obj)]}},
                   Q={"1/Q":delta(obj)})
        a,b=run([stage(1,obj,["Vexa Orrin is the candidate."]),
                 stage(2,obj,docs=[("archive:1","new","The folio credited this author.")])],judge)
        self.assertEqual([(kind,slot) for kind,_,slot in judge.calls if kind=="Q"],[("Q","1/Q")])
        self.assertEqual(b["ledger_after"]["bet"],a["ledger_after"]["bet"])
        self.assertTrue(b["audit"]["q_skipped_empty_step"])
        self.assertEqual(b["verified_q"]["missing_reactions"],[])
        self.assertEqual(b["calls"]["Q"]["reactions"],[dict(id="E1",reaction="没提",said_in=None)])
        self.assertEqual(b["unheeded"],[])
        self.assertEqual(b["audit"]["background_unmentioned_suppressed"],0)

    def test_submitted_answer_still_reaches_q_without_thought(self):
        judge=Mock(Q={"1/Q":delta()})
        row,=run([stage(1,"folio",answer=["Vexa Orrin wrote it."])],judge)
        sent=next(body for kind,body,_ in judge.calls if kind=="Q")
        self.assertEqual(sent["thinking"],[])
        self.assertEqual(sent["submitted"],[dict(id="ANS1",text="Vexa Orrin wrote it.")])
        self.assertFalse(row["audit"]["q_skipped_empty_step"])

    def test_g_separates_variants_by_complete_input_and_ignores_unshown_facts(self):
        from g_v201 import g_plan
        fact1=dict(id="1.1.1",object="Vexa Orrin",role="author",quote="The folio named her.",conditions=[])
        fact2=fact1|{"quote":"A revised folio also named her."}
        rows={"a":[dict(step=1,unheeded=[fact1],got=[fact2])],
              "b":[dict(step=1,unheeded=[fact2])]}
        case=dict(question="Who wrote it?",conditions=COND)
        requests, refs=g_plan(case,"Vexa Orrin",rows,"audit")
        self.assertEqual(len(requests),2)
        self.assertEqual(len(refs),2)
        self.assertEqual({key for _,key in refs},{*requests})
        self.assertTrue(all(set(b)=={"question","conditions","reference_answer","fact"} for b in requests.values()))
        self.assertTrue(all(set(b["fact"])=={"object","role","quote","conditions"} for b in requests.values()))
        self.assertEqual(len(g_plan(case,"Vexa Orrin", rows|{"b":rows["a"]},"audit")[0]),1)
        self.assertEqual(g_plan(case,None,rows,"audit"),({},[]))

    def test_g_schema_requires_a_frozen_relation_and_nonempty_reason(self):
        from g_v201 import g_label
        self.assertEqual(g_label(dict(reason="It identifies the author.",answer_relation="关键线索")),
                         dict(reason="It identifies the author.",answer_relation="关键线索"))
        self.assertIsNone(g_label(dict(reason="It is relevant.",answer_relation="other")))
        for reason in ("fact "*13, "fact "*26):
            item=dict(reason=reason,answer_relation="命中答案")
            self.assertEqual(g_label(item),item)
        for reason in ("", "   ", None):
            self.assertIsNone(g_label(dict(reason=reason,answer_relation="命中答案")))


    def test_context_32k_passes_service_guard(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from qwen_v201 import checked_clients
        from unittest.mock import patch
        endpoints=[f"http://127.0.0.1:{41001+i}/v1" for i in range(4)]
        service=dict(job="synthetic",tp=1,replicas=4,context=32768,model="Qwen3.5-27B",endpoints=endpoints)
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            smoke=root/"SMOKE.json"
            smoke.write_text(json.dumps(dict(gate_passed=True,passed=5,expected=5,
                                             cases=[dict(replica=i) for i in range(4)])),encoding="utf8")
            with patch("qwen_v201.transport"):
                self.assertEqual(len(checked_clients(service,"synthetic",root,None,smoke)),4)
            with self.assertRaises(AssertionError):
                checked_clients(service|{"context":16384},"synthetic",root,None,smoke)

    def test_archive_repairs_search_and_preserves_all_other_fields(self):
        from repair_v31_archive import repair
        step=dict(step=1,round_id=3,query=["open None","open None","open doc_7"],
                  docs=[{"doc":"d1","text":"A document."}],after=[{"id":"N1","text":"Maybe."}])
        original={"V31":{"trace":dict(question="What is known?",steps=[step])},
                  "other":{"trace":dict(question="Another?",steps=[dict(step=1,query=["retain me"])])}}
        actions={"trace":[dict(round_id=3,name="search",arguments={"query":"first search"}),
                          dict(round_id=3,name="search-server-search",arguments={"query":"specific exact wording"}),
                          dict(round_id=3,name="open",arguments={"docid":"doc_7"})]}
        fixed=repair(original,actions)
        self.assertEqual(fixed["V31"]["trace"]["steps"][0],step|{"query":["first search","specific exact wording","open doc_7"]})
        self.assertEqual(fixed["other"],original["other"])
        self.assertEqual(original["V31"]["trace"]["steps"][0]["query"][0],"open None")
        with self.assertRaises(ValueError):
            repair(original,{"trace":actions["trace"][:-1]})

if __name__ == "__main__":
    unittest.main()
