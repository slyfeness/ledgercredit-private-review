import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ledger_v21 import run_chain, finish_pipeline
from qwen_v201 import wire
from run_v21 import Gateway, ReadOnlyR0

A="Orin Vale"
B="Vela Dorne"
LINK="Marn District"
COND=[dict(id="c1",text="opened as a village",role="target"),
      dict(id="c2",text="linked district",role="district"),
      dict(id="A",text="requested name",role="target")]
PROMPTS={k:k for k in ("T","D","Q","V")}


def stage(n, query="", text=None, docs=(), answer=None):
    return dict(step=n,query=[query] if query else [],docs=[
        dict(doc=name,text=body,status="新") for name,body in docs
    ],after=[] if text=="" else [dict(id="N1",text=text or f"Looking at the results for step {n}.")],
        answer=[dict(id="ANS1",text=answer)] if answer else [])


def q(bet=None, *, discussed=(), assumptions=()):
    return dict(discussed=list(discussed),assumptions=list(assumptions),bet=bet)


def item(entity=A,action="采纳",basis="本步文档",ids=("E1",),**extra):
    return dict(entity=entity,action=action,basis=basis,evidence_ids=list(ids),conflict=None,
                reason=None,said_in="N1")|extra


def doc(entity=A,role="target",effect="支持",**link):
    return dict(facts=[dict(object=entity,role=role,sent_ids=["S1"],gist="Fact.",
                     conditions=[dict(id="c1",effect=effect)|link])])


def targets(entity,role="target",conditions=("c1",)):
    return dict(targets=[dict(object=entity,role=role,conditions=list(conditions))],
                repeat_of=None,self_constraints=[])


def premise(term):
    return dict(text=term,terms=[term],said_in="N1",status="新加")


def execute(steps, outputs=None, *, finish=True):
    raw=outputs or {}
    calls=[]
    def judge(kind,prompt,body,slot):
        calls.append((kind,body,slot))
        return raw.get(slot,{"T":targets("未知",None,()),"D":{"facts":[]},"Q":q(),"V":{}}[kind])
    case=dict(question="Name the required village.",conditions=COND,answer_role="target",
              linked_roles=["district"],steps=steps)
    rows=run_chain(case,judge,PROMPTS)
    if finish:
        rows=finish_pipeline({"trace":rows},lambda jobs:{x["key"]:"无关干扰" for x in jobs})["trace"]
    return rows,calls


class V21(unittest.TestCase):
    def test_year_premise_uses_in_range_year_and_retires(self):
        r,_=execute([stage(1,"opening",text="Use 2012–2015."),stage(2,"different"),
            stage(3,"opening 2013"),stage(4,"archives"),stage(5,"sources")],
            {"1/Q":q(assumptions=[premise("2012–2015")])})
        self.assertIn("沿限定走",r[2]["mechanisms"])
        self.assertTrue(r[3]["premises_active"])
        self.assertEqual(r[4]["premises_active"],[])

    def test_literal_premise_persists_without_being_readded(self):
        r,_=execute([stage(1,"South African origin","Assume South African."),
            stage(2,"South African history"),stage(3,"South African records")],
            {"1/Q":q(assumptions=[premise("South African")])})
        self.assertIn("自加限定",r[0]["mechanisms"])
        self.assertNotIn("沿限定走",r[0]["mechanisms"])
        self.assertTrue(all("沿限定走" in x["mechanisms"] for x in r[1:]))
        self.assertEqual(r[2]["premises_active"][0]["added_step"],1)

    def test_memory_bet_counts_from_third_step_only(self):
        r,_=execute([stage(i,A,f"{A} remains the candidate at step {i}.") for i in range(1,4)],
                    {f"{i}/Q":q(A) for i in range(1,4)})
        self.assertEqual([r["bet_grounded"] for r in r],[False]*3)
        self.assertEqual(["坚持无据候选" in row["mechanisms"] for row in r],[False,False,True])

    def test_rejected_grounded_candidate_counts_after_second_rebet(self):
        r,_=execute([stage(1,A,f"Rule out {A} because it was a village.",[("1",f"{A} was a village.")]),
                     stage(2,A,f"Consider {A} again."),stage(3,A,f"Keep pursuing {A}.")],
                    {"1/D1":doc(),"1/Q":q(discussed=[item(action="否定",reason="mismatch")]),
                     "1/V1":{"actually_rejected":True,"verdict":"成立","in_question":True},
                     "2/Q":q(A),"3/Q":q(A)})
        self.assertTrue(r[2]["bet_grounded"])
        self.assertFalse("坚持无据候选" in r[1]["mechanisms"])
        self.assertIn("坚持无据候选",r[2]["mechanisms"])

    def test_conflict_is_retained_on_switch_and_reappears_on_rebet(self):
        steps=[stage(i,("other angle" if i==7 else "search records"),
                     f"Step {i}: {A} or {B}.") for i in range(1,8)]
        out={f"{i}/Q":q(A if i<5 or i==7 else B) for i in range(1,8)}
        out["4/Q"]=q(A,discussed=[item(action="只是提到",ids=(),conflict={"condition":"c1","text":"Does not fit."})])
        r,_=execute(steps,out)
        self.assertEqual(r[4]["conflicts_open"][0]["object"],A)
        self.assertNotIn("知错不改",r[4]["mechanisms"])
        self.assertIn("知错不改",r[6]["mechanisms"])

    def test_adopting_a_refutation_is_a_known_conflict(self):
        r,_=execute([stage(1,A,f"{A} is a town and fits.",[("1",f"{A} was a town.")])],
            {"1/D1":doc(effect="否定",requires="village",conflict_span="was a town"),
             "1/Q":q(A,discussed=[item()])})
        self.assertIn("知错不改",r[0]["mechanisms"])

    def test_missing_language_demotes_adoption(self):
        r,_=execute([stage(1,A,f"Still need to verify {A}.",[("1",f"{A} was a village.")])],
                    {"1/D1":doc(),"1/Q":q(A,discussed=[item()])})
        self.assertEqual(r[0]["q_verified"]["discussed"][0]["action"],"只是提到")
        self.assertNotIn("有进展",r[0]["mechanisms"])

    def test_cross_role_cannot_support_or_refute_other_role(self):
        r,_=execute([stage(1,LINK,f"I am checking {LINK}.",[("1",f"{LINK} contains several villages.")])],
                    {"1/D1":doc(LINK,"district")})
        f=r[0]["facts"][0]
        self.assertEqual(f["conditions"][0]["effect"],"线索")
        self.assertTrue(f["conditions"][0]["downgrade"])

    def test_invalid_conflict_span_is_demoted(self):
        r,_=execute([stage(1,A,f"Consider {A}.",[("1",f"{A} was a town.")])],
                    {"1/D1":doc(effect="否定",requires="village",conflict_span="never existed")})
        self.assertEqual(r[0]["facts"][0]["conditions"][0]["effect"],"线索")

    def test_old_result_followed_by_submission_gives_p5(self):
        r,_=execute([stage(1,A,"Read a document.",[("1",f"{A} was a village.")]),
                     stage(2,"compile",f"Earlier results establish that {A} was a village."),stage(3,"",answer=A)],
                    {"1/D1":doc(),"2/Q":q(A,discussed=[item(basis="以前结果")])})
        self.assertIn("P5",[x["rule"] for x in r[1]["mechanism_evidence"]])
        self.assertTrue(r[1]["evidence"][0]["old"])

    def test_rejection_years_only_in_1000_to_2099(self):
        for year,expected in [(1998,True),(9999,False),(999,False),(2100,False)]:
            with self.subTest(year=year):
                r,_=execute([stage(1,A,"Use 2012–2015."),stage(2,A,f"Reject {A}, reference {year}.")],
                    {"1/Q":q(A,assumptions=[premise("2012–2015")]),
                     "2/Q":q(discussed=[item(action="否定",ids=[],reason=str(year))]),
                     "2/V1":{"actually_rejected":True,"verdict":"成立","in_question":True}})
                self.assertEqual("无效排除" in r[1]["mechanisms"],expected)

    def test_related_entity_search_keeps_answer_bet(self):
        r,_=execute([stage(1,A,f"Candidate {A}."),stage(2,LINK,f"Investigate {LINK}.")],
                    {"1/Q":q(A),"2/T":targets(LINK,"district",("c2",)),"2/Q":q(LINK)})
        self.assertEqual(r[1]["bet"],A)
        self.assertTrue(any(x["type"]=="查桥" for x in r[1]["state_changes"]))
        self.assertNotIn("切换对象",[x["type"] for x in r[1]["state_changes"]])

    def test_empty_step_does_not_call_q_and_preserves_bet(self):
        r,calls=execute([stage(1,A,f"Candidate {A}."),stage(2,A,"")],{"1/Q":q(A)})
        self.assertFalse(any(k=="Q" and s=="2/Q" for k,_,s in calls))
        self.assertEqual(r[1]["bet"],A)

    def test_confirmation_canonicalizes_from_the_fact_not_q_surname(self):
        r,_=execute([stage(1,A,f"{A} fits as a village.",[("1",f"{A} was a village.")])],
                    {"1/D1":doc(),"1/Q":q(A,discussed=[item("Vale")])})
        self.assertEqual([(x["object"],x["condition"]) for x in r[0]["ledger_after"]["confirmed"]],[(A,"c1")])

    def test_all_chains_before_g_then_mechanisms_and_no_verdict_in_q(self):
        steps=[stage(1,A,f"Maybe {A}.",[("1",f"{A} was a village.")]),
               stage(2,A,f"I ignored {A}.")]
        r,calls=execute(steps,{"1/D1":doc()},finish=False)
        using=steps[:1]+[stage(2,A,f"{A} was a village and fits.")]
        s,_=execute(using,{"1/D1":doc(),"2/Q":q(A,discussed=[item(basis="以前结果")])},finish=False)
        body=next(body for k,body,slot in calls if slot=="1/Q")
        self.assertEqual(set(body["evidence"][0]),{"id","object","role","quote","old"})
        def label(jobs):
            self.assertTrue(all("mechanisms" not in row for row in r+s))
            self.assertEqual(len(jobs),2)
            self.assertTrue(all(j["step"]==1 for j in jobs))
            return {j["key"]:"关键线索" for j in jobs}
        result=finish_pipeline({"one":r,"two":s},label)
        self.assertIn("放过线索",result["one"][0]["mechanisms"])
        self.assertNotIn("放过线索",result["two"][0]["mechanisms"])


    def test_empty_step_cannot_send_unseen_evidence_to_g(self):
        steps=[stage(1,A,f"Candidate {A}."),stage(2,A,"",[("1",f"{A} was a village.")])]
        r,_=execute(steps,{"1/Q":q(A),"2/D1":doc()},finish=False)
        captured=[]
        result=finish_pipeline({"trace":r},lambda jobs:captured.extend(jobs) or {})
        self.assertEqual(captured,[])
        self.assertEqual(result["trace"][1]["evidence"],[])
        self.assertNotIn("放过线索",result["trace"][1]["mechanisms"])

    def test_previous_memory_adoption_does_not_become_new_document_candidate(self):
        r,_=execute([stage(1,A,f"From memory I think {A} fits."),
                     stage(2,A,f"{A} is also verified as a village.",[("1",f"{A} was a village.")])],
                    {"1/T":targets(A),"1/Q":q(discussed=[item(basis="记忆或猜测",ids=[])]),
                     "2/D1":doc(),"2/Q":q(A,discussed=[item()])})
        self.assertNotIn("P1",[x["rule"] for x in r[1]["mechanism_evidence"]])
        self.assertIn("P2",[x["rule"] for x in r[1]["mechanism_evidence"]])

    def test_t_filters_numbers_generic_and_duplicate_names_and_caps_prior(self):
        objects=["1963 1964 1965","driver","knee injury",A,A.lower(),B,
                 "Nera Alis","Kora Vent","Havel Pera"]
        raw=targets(A) | {"targets":[dict(object=x,role="target",conditions=["c1"]) for x in objects]}
        steps=[stage(1," ".join(objects)),stage(2,"broader search")]
        rows,calls=execute(steps,{"1/T":raw})
        expected=[A,B,"Nera Alis","Kora Vent"]
        self.assertEqual([x["object"] for x in rows[0]["intent"]["targets"]],expected)
        history=next(body["prior"] for k,body,slot in calls if slot=="2/T")
        self.assertEqual([x["object"] for x in history[0]["targets"]],expected)

    def test_missing_and_linked_objects_do_not_open_conflicts(self):
        details=dict(condition="c1",text="Still need to find the opening year.")
        local=dict(condition="c2",text="It does not match the requirement.")
        rows,_=execute([stage(1,A,"Still need to find the opening year. The district does not match.")],
                       {"1/T":targets(LINK,"district",("c2",)),
                        "1/Q":q(A,discussed=[item(action="只是提到",ids=(),conflict=details),
                                             item(LINK,action="只是提到",ids=(),conflict=local)])})
        self.assertEqual(rows[0]["conflicts_open"],[])

    def test_memory_passersby_are_dismissed_and_unsupported_repeat_skips_v(self):
        rows,calls=execute([stage(1,A,f"I am checking {A}."),
                           stage(2,A,f"Rule out {A} and {B} for a mismatch."),
                           stage(3,A,f"Already ruled out {A}.")],
                          {"1/Q":q(A),
                           "2/Q":q(discussed=[item(action="否定",ids=()),item(B,action="否定",ids=())]),
                           "2/V1":{"actually_rejected":True,"verdict":"成立","in_question":True},
                           "3/Q":q(discussed=[item(action="否定",ids=())])})
        self.assertEqual([slot for kind,_,slot in calls if kind=="V"],["2/V1"])
        self.assertEqual(rows[-1]["ledger_after"]["rejected"],[A])
        self.assertEqual([d["object"] for d in rows[-1]["ledger_after"]["dismissed"]],[B])

    def test_document_names_are_not_premises_but_scope_and_outside_years_can_be(self):
        steps=[stage(1,"sources","Read the results.",[("1",f"{A} met Arven Glassworks in Norway.")]),
               stage(2,"Arven Glassworks Norway 1994 1984","Checking those constraints.")]
        extraction=doc(effect="线索")
        constraints=[dict(term=term,kind=kind) for term,kind in
                     (("Arven Glassworks","organization"),("Norway","country"),("1994","year"),("1984","year"))]
        case=dict(question="Find the village.",answer_role="target",linked_roles=[],
                  conditions=[COND[0]|{"text":"opened in the early 1990s"}],steps=steps)
        raw={"1/D1":extraction,"2/T":targets("未知",None,())|{"self_constraints":constraints}}

        def judge(kind,prompt,body,slot):
            return raw.get(slot,{"T":targets("未知",None,()),"D":{"facts":[]},"Q":q(),"V":{}}[kind])

        rows=run_chain(case,judge,PROMPTS)
        self.assertEqual([item["terms"] for item in rows[1]["premises_active"]],[["Norway"],["1984"]])

    def test_q_removes_mismatched_citation_and_merges_duplicate_entity(self):
        rows,_=execute([stage(1,A,f"{A} formed a village in 1998.",[("1",f"{A} formed a village in 1998."),
                                                                     ("2",f"{A} resigned recently.")])],
                       {"1/D1":doc(),"1/D2":doc(),
                        "1/Q":q(A,discussed=[item(action="只是提到",ids=()),
                                             item(A.lower(),ids=("E1","E2"))])})
        verified=rows[0]["q_verified"]
        self.assertEqual(len(verified["discussed"]),1)
        self.assertEqual(verified["discussed"][0]["action"],"采纳")
        self.assertEqual(verified["discussed"][0]["evidence_ids"],["E1"])
        self.assertEqual(verified["audit"]["evidence_content_filtered"],1)


class StubClient:
    def __init__(self, outcomes):
        self.outcomes=iter(outcomes)

    def complete(self, request):
        finish, parsed=next(self.outcomes)
        return dict(request=request,finish_reason=finish,http_status=200,parsed=parsed,
                    output_tokens=request["max_tokens"] if finish=="length" else 12,
                    raw_response=json.dumps({"choices":[{"message":{"content":"{}"}}]}))


class V211Requests(unittest.TestCase):
    def test_t_length_retry_changes_only_presence_penalty_and_replays(self):
        expected=targets(A)
        with TemporaryDirectory() as temp:
            path=Path(temp)
            online=Gateway(path,[StubClient([("length",None),("stop",expected)])],PROMPTS,True)
            self.assertEqual(online.call(Path("chain"),"T",{},"1/T",0),expected)
            receipt=json.loads((path/"receipts/chain/1/T.json").read_bytes())
            initial,retry=[a["request"] for a in receipt["attempts"]]
            self.assertEqual(initial["max_tokens"],768)
            self.assertEqual(retry,initial|{"presence_penalty":0.5})
            self.assertEqual(online.counts["T"]["fallbacks"],0)
            replay=Gateway(path,[ReadOnlyR0()],PROMPTS,False)
            self.assertEqual(replay.call(Path("chain"),"T",{},"1/T",0),expected)
            self.assertEqual(replay.counts,online.counts)

    def test_individual_fallback_then_budget_check_and_matching_chain_state(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)
            client=StubClient([("stop",None),("stop",None)])
            gate=Gateway(path,[client],PROMPTS,True)
            result=gate.call(Path("chain"),"Q",{},"2/Q",0)
            self.assertEqual(result,{"_fallback":True,"discussed":[],"assumptions":[],"bet":None})
            self.assertEqual(gate.counts["Q"]["fallbacks"],1)
            self.assertFalse(gate.stop.is_set())
            with self.assertRaisesRegex(RuntimeError,"fallback rate"):
                gate.check_fallback_budget(("Q",),final=True)
            rows,_=execute([stage(1,A),stage(2,A)],{"1/Q":q(A),"2/Q":result,
                "2/T":{"_fallback":True,"targets":[dict(object="未知",role=None,conditions=[])],
                       "repeat_of":None,"self_constraints":[]}})
            self.assertEqual(rows[1]["bet"],A)
            self.assertIsNone(rows[1]["intent"]["repeat_of"])

    def test_exact_d_receipt_reuse_without_counting_new_request(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            old_receipts=root/"old"
            target=old_receipts/"chain/1/D1.json"
            target.parent.mkdir(parents=True)
            response=StubClient([("stop",doc())]).complete(wire("D",{"query":"example"},"microcot"))
            target.write_text(json.dumps(dict(kind="D",attempts=[response],error=None)),encoding="utf8")
            gate=Gateway(root,[StubClient([("stop",{"facts":[]})])],PROMPTS,True,reuse_d=old_receipts)
            self.assertEqual(gate.call(Path("chain"),"D",{"query":"example"},"1/D1",0),doc())
            self.assertEqual(gate.call(Path("chain"),"D",{"query":"different"},"1/D1-other",0),{"facts":[]})
            self.assertEqual(gate.counts["D"]["calls"],1)
            self.assertEqual(gate.counts["D"]["reused"],1)
            self.assertEqual(gate.counts["D"]["logical"],2)


if __name__=="__main__":
    unittest.main()
