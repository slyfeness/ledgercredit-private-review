import unittest

from test_v21 import A, B, COND, LINK, doc, item, q, stage, targets
import test_m22
from test_v212 import tags


class M222(unittest.TestCase):
    def test_conflict_exact_full_and_adjacent_windows(self):
        from rules_m22 import valid_conflict
        segments=["The artifact came neither","from that province nor that period.",
                  "The previous owner lived by the sea."]
        self.assertTrue(valid_conflict("neither from that province nor that period",segments))
        self.assertTrue(valid_conflict("neither from that province nor that period",[],
                                       full_text=" ".join(segments)))
        self.assertFalse(valid_conflict("artifact came neither previous owner lived by sea",segments))
        self.assertFalse(valid_conflict("not mentioned",["not mentioned"]))

    def test_vague_quote_does_not_block_specific_premise(self):
        from rules_m22 import premise_in_question
        case=dict(question="Which village is in a coastal district?",conditions=COND)
        self.assertTrue(premise_in_question({"terms":["coastal district"],"question_quote":"a coastal district"},case))
        self.assertFalse(premise_in_question({"terms":["Velnor Reach"],"question_quote":"a coastal district"},case))

    def test_nongold_quote_core_uses_new_attribute(self):
        from rules_m22 import restates_question
        case=dict(question="A coastal village that uses a workshop",conditions=COND)
        self.assertTrue(restates_question(dict(object="Orin Vale",quote="Orin Vale is a coastal village."),case))
        self.assertFalse(restates_question(dict(object="Orin Vale",quote="Orin Vale produces glazed green tiles."),case))

    def test_deduplicates_rejected_gold_without_new_citation(self):
        steps=[stage(1,A,f"Reject {A} as a candidate."),stage(2,B,f"Reject {A} again.")]
        outputs={f"{i}/Q":q(A,discussed=[item(action="否定",ids=())]) for i in (1,2)}
        result,_=test_m22.M22.replay(self,steps,outputs,reference=A,m222=True)
        self.assertIn("无效排除",result[0]["mechanisms"])
        self.assertNotIn("无效排除",result[1]["mechanisms"])
        self.assertEqual(result[1]["q_verified"]["audit"]["repeat_rejection_no_new_evidence"],1)

    def test_t_premise_needs_q_category(self):
        t=targets(A)
        t["self_constraints"]=[{"term":"Norwegian","kind":"country"}]
        steps=[stage(1,"Norwegian archives","It might be Norwegian." )]
        assumptions=[dict(text="Norwegian",terms=["Norwegian"],kind="候选",status="新加",said_in="N1")]
        _,calls=test_m22.M22.replay(self,steps,{"1/T":t,"1/Q":q(A,assumptions=assumptions)},m222=True)
        self.assertFalse(any(k=="P" for k,_,_ in calls))

    def test_conflict_disables_p1_and_keeps_confirmation(self):
        trace=[stage(1,A,f"{A} opened as a village in 1998, but no relevant district matches.",
                     [("1",f"{A} opened as a village in 1998.")])]
        conflict=dict(condition="c2",quote="no relevant district matches",text="district mismatch")
        outputs={"1/T":targets(A),"1/D1":doc(),"1/Q":q(A,discussed=[item(conflict=conflict)])}
        rows,_=test_m22.M22.replay(self,trace,outputs,m222=True)
        self.assertNotIn("P1",tags(rows[0],"有进展"))
        self.assertIn("P2",tags(rows[0],"有进展"))

    def test_related_conflict_stays_open_when_parent_is_kept_or_submitted(self):
        first=targets(A)
        first["targets"].extend(targets(LINK,"district",("c2",))["targets"])
        problem=dict(condition="c2",quote="does not fit the criterion",text="mismatch")
        candidates={"1/T":first,"1/Q":q(A,discussed=[item(LINK,action="只是提到",ids=(),conflict=problem)])}
        s1=stage(1,f"{A} {LINK}",f"{LINK} does not fit the criterion.")
        for held,answer,expected in ((A,None,True),(B,A,True),(B,None,False)):
            t2=stage(2,held,f"Reject {LINK}. We can proceed.",answer=answer)
            result,_=test_m22.M22.replay(self,[s1,t2],candidates|{
                "2/T":targets(held),"2/Q":q(held,discussed=[item(LINK,action="否定",ids=())])},
                reference="a fictional object",m222=True)
            self.assertEqual(len(result[0]["conflicts_open"]),1)
            self.assertEqual(bool(result[1]["conflicts_open"]),expected)

    def test_credit_uses_frozen_capped_allocation_and_reports_both_routes(self):
        from m222_credit_ab import trajectory
        case=dict(question="Identify a village.",conditions=COND,
                  steps=[stage(1,A,"Search again."),stage(2,B,"Done.",answer=A)])
        first=dict(step=1,intent={"queries":[A],"targets":[]},facts=[],unheeded=[],evidence=[],
                   q_verified={"discussed":[]},ledger_after={"confirmed":[]},bet=A,
                   mechanisms=["原地打转"],mechanism_evidence=[dict(mechanism="原地打转",rule="T-stall")])
        final=first|{"step":2,"mechanisms":[],"mechanism_evidence":[]}
        for route in "AB":
            result=trajectory(case,[first,final],"C",route)
            self.assertEqual(result["roles"],{1:"R",2:"F"})
            self.assertEqual(result["outcome"]["status"],"C")

    def test_recall_panel_cannot_include_system_fields(self):
        from m222_holdout import clean_raw
        with self.assertRaises(AssertionError):
            clean_raw(dict(question="fictional",conditions=[],reference_answer="fictional",
                           steps=[dict(step=1,after=[dict(text="example",q="leak")])]),
                      {"steps":[dict(step=1)]})

    def test_route_a_refusal_and_late_search(self):
        from route_a import effective_outcome, project
        source={"steps":[dict(step=17,query=["find more"],before=[],after=[],
                    docs=[],answer=[{"text":"I could not determine a clear answer."}])]}
        row=dict(step=17,bet=A,intent={"queries":["find more"]},mechanisms=[],mechanism_evidence=[])
        self.assertEqual(effective_outcome(source,"W")["status"],"N")
        self.assertEqual(project(source,[row],"W")[0]["role"],"R")
        self.assertEqual(project(source,[row],"W")[0]["mechanisms"],["该交没交"])
        source["steps"][0]["answer"]=[{"text":"I couldn't identify other examples. Final answer: Velnor Reach."}]
        self.assertEqual(project(source,[row],"C")[0]["role"],"F")

    def test_route_a_neutralizes_p3_and_keeps_other_progress(self):
        from route_a import project
        source={"steps":[dict(step=1,query=["lookup"],before=[],after=[],docs=[])]}
        row=dict(step=1,bet=A,intent={"queries":["lookup"]},mechanisms=["有进展"],
            mechanism_evidence=[dict(mechanism="有进展",rule="P3")])
        self.assertEqual(project(source,[row],"N")[0]["role"],"K")
        row["mechanism_evidence"].append(dict(mechanism="有进展",rule="P2"))
        self.assertEqual(project(source,[row],"N")[0]["role"],"C")
