import unittest
from prepare import submitted_answer
from annotate import derived, check_conditions, check_call, check_round, result_snippets

def rd(i, candidate=None, closed=(), used=(), status="ok"):
    return dict(round_id=i,current_candidate=candidate,closed_conditions=list(closed),
                used_feedback=list(used),status=status)

def ev(i, r, target=("c1",), entity="Oak", outcome="no_info", strategy=False,
       changed=False, fed=True, status="ok"):
    return dict(call_idx=i,round_id=r,target=list(target),target_entity=entity,outcome=outcome,
                strategy_change=strategy,next_step_changed=changed,fed_to_model=fed,status=status)

C = [{"id":"c1","type":"identity"},{"id":"c2","type":"field"},{"id":"c3","type":"peripheral"}]

class AnnotationTest(unittest.TestCase):
    def test_closure_checks_evidence_after_call_and_ignores_peripheral(self):
        rs=[rd(1,"Elm"),rd(2,"Oak"),rd(3,"oak",["c2"]),rd(4,"Oak")]
        cs=[ev(1,2,outcome="supported")]
        d=derived(C,cs,rs," Oak ")
        self.assertEqual((d["lock_round_id"],d["closure_round_id"]),(2,3))
        self.assertIsNone(derived(C,[ev(1,2,outcome="supported",fed=False)],rs,"Oak")["closure_round_id"])

    def test_no_submission_or_unobserved_candidate_does_not_lock(self):
        rs=[rd(1,"Oak"),rd(2),rd(3,"Oak"),rd(4,status="judge_failed")]
        self.assertIsNone(derived(C,[],rs,"Oak")["lock_round_id"])
        self.assertIsNone(derived(C,[],rs,None)["lock_round_id"])

    def test_adoption_uses_a_two_round_window_and_explicit_return_use(self):
        rs=[rd(1,"Oak"),rd(2,"Oak"),rd(3,"Oak",["c1"],[{"call_idx":2,"condition_ids":["c2"]}]),
            rd(4,"Oak"),rd(5,"Oak",["c1"])]
        cs=[ev(1,1,outcome="supported"),ev(2,2,target=("c2",),outcome="supported"),
            ev(3,3,outcome="supported"),ev(4,4,target=("c3",),outcome="supported")]
        d=derived(C,cs,rs,"Oak")
        self.assertEqual([x["call_idx"] for x in d["adopted"]],[1,2,3])
        self.assertEqual([x["call_idx"] for x in d["retrieved_not_adopted"]],[4])

    def test_single_target_next_step_change_links_to_following_round(self):
        rs=[rd(1,"Oak"),rd(2,"Elm")]
        cs=[ev(1,1,outcome="supported",changed=True)]
        self.assertEqual(derived(C,cs,rs,"Elm")["adopted"],
                         [{"call_idx":1,"condition":"c1","round_id":2}])

    def test_unfed_and_failed_rounds_get_audit_states(self):
        rs=[rd(1,"Oak"),rd(2,status="judge_failed"),rd(3,"Oak")]
        cs=[ev(1,1,outcome="supported"),ev(2,3,outcome="supported",fed=False)]
        d=derived(C,cs,rs,"Oak")
        self.assertEqual([x["call_idx"] for x in d["adoption_unresolved"]],[1])
        self.assertEqual([x["call_idx"] for x in d["retrieved_not_adopted"]],[2])

    def test_loops_break_on_feedback_strategy_candidate_and_next_step(self):
        rs=[rd(r,"Oak" if r<8 else "Elm") for r in range(1,13)]
        cs=[ev(1,1),ev(2,2),ev(3,3,outcome="refuted"),ev(4,4),ev(5,5,strategy=True),
            ev(6,6),ev(7,7),ev(8,8),ev(9,9,changed=True),ev(10,10,target=("c2",)),
            ev(11,11),ev(12,12)]
        d=derived(C,cs,rs,"Elm")
        self.assertEqual([g["calls"] for g in d["loop_groups"]],[[1,2],[6,7],[11,12]])
        self.assertEqual(d["repeated_call_indices"],[2,7,12])
        self.assertEqual(d["resumed_call_indices"],[11])

    def test_broad_exploration_and_failed_label_do_not_form_loops(self):
        rs=[rd(i,"Oak") for i in range(1,6)]
        cs=[ev(1,1),{"call_idx":2,"round_id":2,"status":"judge_failed"},ev(3,3),ev(4,4,target=("none",)),
            ev(5,5,target=("none",))]
        self.assertEqual(derived(C,cs,rs,"Oak")["loop_groups"],[])

    def test_condition_original_spans_and_ids_are_validated(self):
        row={"conditions":[{"id":"c1","text":"the founding year","type":"field","objects":["club"]}]}
        self.assertEqual(check_conditions(row,"Find the founding year."),row)
        with self.assertRaises(ValueError):
            check_conditions(row,"Find the opening year.")

    def test_call_evidence_must_be_one_contiguous_short_quote(self):
        row={"call_idx":1,"target":["c1"],"target_entity":"Oak","strategy_change":False,
             "outcome":"supported","evidence_quote":"founded in 1980","next_step_changed":False}
        self.assertEqual(check_call(row,1,{"c1"},[{"title":"Oak","snippet":"Oak was founded in 1980."}]),row)
        with self.assertRaises(ValueError):
            check_call(row,1,{"c1"},[{"title":"Oak","snippet":"Oak was founded in 1981."}])

    def test_no_info_rejects_evidence_and_none_mixed_with_ids(self):
        row={"call_idx":1,"target":["none","c1"],"target_entity":None,"strategy_change":False,
             "outcome":"no_info","evidence_quote":"","next_step_changed":False}
        with self.assertRaises(ValueError):
            check_call(row,1,{"c1"},[])

    def test_round_use_must_reference_eligible_call_and_condition(self):
        row={"current_candidate":"Oak","closed_conditions":["c1"],"used_feedback":[{"call_idx":7,"condition_ids":["c1"]}]}
        self.assertEqual(check_round(row,{"c1"},{7:{"c1"}}),row)
        with self.assertRaises(ValueError):
            check_round(row,{"c1"},{8:{"c1"}})

    def test_submitted_answer_uses_only_the_recorded_final(self):
        rounds=[{"content":"earlier statement"},{"content":"**Final answer:** **Oak**"}]
        self.assertEqual(submitted_answer({"status":"MODEL_FINAL_STOP"},rounds),"Oak")
        self.assertIsNone(submitted_answer({"status":"CONTEXT_LIMIT_STOP"},rounds))

    def test_summary_only_sends_five_titles_and_bounded_snippets(self):
        items=[{"title":f"Title {i}","snippet":"x"*1600} for i in range(7)]
        self.assertEqual(result_snippets(items)[-1],{"title":"Title 4","snippet":"x"*1200})
        self.assertEqual(len(result_snippets(items)),5)

if __name__=="__main__":
    unittest.main()

