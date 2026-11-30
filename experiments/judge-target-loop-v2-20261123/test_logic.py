import unittest
from logic import validate_call, advance, derive, norm

def call(i,r,p="c1",outcome="no_info",strategy="none",name="A",changed=False):
    return dict(call_idx=i,round_id=r,primary_target=p,outcome=outcome,strategy_type=strategy,
                target_entity=name,next_step_changed=changed,status="ok",fed_to_model=True)
def rd(r, name="A", action="keep", add=(), closed=(), status="ok"):
    return dict(round_id=r,status=status,delta={"main_candidate_change":{"action":action,"value":name},
                "closed_add":list(add)},state={"main_candidate":name,"closed_conditions":list(closed)})
C=[{"id":"c1","type":"identity"},{"id":"c2","type":"field"}]

class Timeline(unittest.TestCase):
    def test_loops_use_primary_and_candidate_change_only(self):
        calls=[call(1,1),call(2,2,name="B",changed=True),call(3,3),call(4,4,"c2"),call(5,5),call(6,6)]
        rounds=[rd(i,action="set" if i in (1,3) else "keep") for i in range(1,7)]
        d=derive(C,calls,rounds,{"A":True},[])
        self.assertEqual([r["calls"] for r in d["loop_groups"]],[[1,2],[5,6]])
        self.assertEqual(d["resumed_call_indices"],[5])
    def test_active_alias_locks_across_set_but_earlier_other_entity_does_not(self):
        rounds=[rd(1,"B","set"),rd(2,"Full A","set"),rd(3,"A","set",["c2"],["c2"])]
        calls=[call(1,2,outcome="supported")]
        d=derive(C,calls,rounds,{"B":False,"Full A":True,"A":True},[])
        self.assertEqual((d["lock_round_id"],d["closure_round_id"]),(2,3))
    def test_adoption_respects_two_round_window_and_reasonable_set_attribution(self):
        rounds=[rd(1),rd(2,"Z","set"),rd(3,add=["c2"]),rd(4,add=["c1"])]
        calls=[call(1,1,outcome="supported",name="Z",changed=True),call(2,1,"c2",outcome="supported"),
               call(3,1,outcome="supported",name="X",changed=True)]
        d=derive(C,calls,rounds,{},[])
        self.assertEqual([r["call_idx"] for r in d["adopted"]],[1,2])
        self.assertEqual([r["call_idx"] for r in d["retrieved_not_adopted"]],[3])
    def test_next_step_change_can_lead_to_same_entity_set_two_rounds_later(self):
        rounds=[rd(1,"Z"),rd(2,"Z"),rd(3,"A","set")]
        calls=[call(1,1,outcome="supported",name="A",changed=True),call(2,2,"c2")]
        d=derive(C,calls,rounds,{},[])
        self.assertEqual(d["adopted"],[{"call_idx":1,"condition":"c1","round_id":3,"basis":"set_after_feedback"}])
        calls[1]=call(2,2,"c1",outcome="refuted",name="A")
        self.assertEqual(derive(C,calls,rounds,{},[])["adopted"],[])

    def test_bind_quote_only_to_supplied_rank(self):
        r=dict(call_idx=2,primary_target="c1",secondary_targets=[],target_entity="A",strategy_type="none",
               strategy_basis="",outcome="supported",evidence={"doc_rank":2,"quote":"NEW YORK, founded in 1900"},
               next_step_changed=False)
        hits=[{"doc_rank":1,"snippet":"London, founded in 2020"},{"doc_rank":2,"snippet":"New York: founded in 1900."}]
        self.assertEqual(validate_call(r,2,{"c1"},hits,[]),r)
        with self.assertRaisesRegex(ValueError,"evidence_quote_wrong_rank"):
            validate_call({**r,"evidence":{**r["evidence"],"doc_rank":1}},2,{"c1"},hits,[])
    def test_keep_and_retract(self):
        delta=dict(main_candidate_change={"action":"keep","value":None},closed_add=["c2"],closed_retract=["c1"])
        self.assertEqual(advance({"main_candidate":"A","closed_conditions":["c1"]},delta),
                         {"main_candidate":"A","closed_conditions":["c2"]})
    def test_normalized_punctuation_does_not_glue_words(self):
        self.assertEqual(norm("A—B  ＴＥＳＴ"),"a b test")

if __name__=="__main__":
    unittest.main()

