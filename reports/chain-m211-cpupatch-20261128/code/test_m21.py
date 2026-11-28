import unittest

from ledger_v201 import conflict_line
from rules_v212 import RuleSet
from test_v21 import A, B, LINK, COND, doc, item, premise, q, stage, targets
from test_v212 import run, tags


def replay(steps,calls,conditions=COND):
    return run(steps,calls,conditions=conditions,
               rules=RuleSet(revised=True,behavioral=True,structural=True,m21=True))[0]


class TestM21(unittest.TestCase):
    def test_missing_language_and_true_conflict(self):
        for text in ("Search results don't explicitly mention social media","not stated in the text"):
            self.assertFalse(conflict_line(text,extended=True))
        for text in ("born in 1980, does not match 1990","not explicitly mentioned and contradicts 1990"):
            self.assertTrue(conflict_line(text,extended=True))

    def test_non_bet_denial_matches_target_role(self):
        conditions=COND+[dict(id="c3",text="The river opens in 2007",role="river")]
        d=doc(LINK,role="river",effect="否定",requires="2007",conflict_span="opened in 1972")
        d["facts"][0]["conditions"][0]["id"]="c3"
        for role,wanted in (("district",False),("river",True)):
            with self.subTest(role=role):
                t=targets(A)
                t["targets"]+=targets(LINK,role,("c3",))["targets"]
                rr=replay([stage(1,f"{A} {LINK}",f"{A} is an option. The {LINK} opened in 1972.",
                                 [("1",f"{LINK} opened in 1972.")])],
                         {"1/T":t,"1/Q":q(A),"1/D1":d},conditions)
                self.assertEqual(any(x.get("hypothesis_bet")==A for x in rr[0]["conflicts_open"]),wanted)

    def test_historical_link_role_blocks_mismatched_denial(self):
        conditions=COND+[dict(id="c3",text="The river opens in 2007",role="river")]
        d=doc(LINK,role="river",effect="否定",requires="2007",conflict_span="opened in 1972")
        d["facts"][0]["conditions"][0]["id"]="c3"
        t=targets(A)
        t["targets"]+=targets(LINK,"district",("c2",))["targets"]
        steps=[stage(1,f"{A} {LINK}",f"I favor {A} and will check {LINK}."),
               stage(2,A,f"{LINK} opened in 1972.",[("1",f"{LINK} opened in 1972.")])]
        rr=replay(steps,{"1/T":t,"1/Q":q(A),"2/T":targets(A),
                         "2/Q":q(A,discussed=[item(LINK,action="只是提到",ids=())]),"2/D1":d},conditions)
        self.assertEqual(rr[1]["conflicts_open"],[])

    def test_same_rule_same_object_deduplicated(self):
        steps=[stage(1,A,f"{A} does not match the opening and identity requirements."),
               stage(2,"archive details",f"I still choose {A}.")]
        # One discussion item per condition, with distinct objects linked to the same main bet.
        t=targets(A)
        t["targets"]+=targets(LINK,"district",("c2",))["targets"]
        rr=replay(steps,{"1/T":t,"1/Q":q(A,discussed=[
             item(A,action="只是提到",ids=(),conflict=dict(condition="c1",text="does not match the opening")),
             item(LINK,action="只是提到",ids=(),conflict=dict(condition="c2",text="does not match the district"))]),
             "2/Q":q(A)})
        self.assertEqual(len(rr[0]["conflicts_open"]),2)
        self.assertEqual(tags(rr[1],"知错不改").count("a"),1)

    def test_recheck_needs_all_condition_pairs(self):
        steps=[stage(1,A,f"{A} opened as a village.",[("1",f"{A} opened as a village.")]),
               stage(2,A+" early years"),stage(3,A+" opening")]
        rr=replay(steps,{"1/T":targets(A),"1/Q":q(A,discussed=[item()]),"1/D1":doc(),
                         "2/T":targets(A,conditions=("c1","A")),"3/T":targets(A)})
        self.assertEqual([r["intent"]["recheck_confirmed"] for r in rr],[False,False,True])

    def test_named_stall_needs_two_prior_matches_and_no_support(self):
        for found in (False,True):
            steps=[stage(i,f"{A} records {i}",f"{A} was a village." if found and i==3 else "Check again.",
                         [("1",f"{A} was a village.")] if found and i==3 else []) for i in range(1,4)]
            outputs={f"{i}/T":targets(A) for i in range(1,4)}
            if found:
                outputs["3/D1"]=doc()
            rr=replay(steps,outputs)
            self.assertEqual(["T-stall" in tags(x,"原地打转") for x in rr],[False,False,not found])

    def test_empty_unknown_stall_separate_branch(self):
        for has_fact in (False,True):
            steps=[stage(1,"archives opening"),stage(2,"village founding",docs=[("1",f"{B} was a village.")] if has_fact else [])]
            outputs={"1/T":targets("未知","target"),"2/T":targets("未知","target")}
            if has_fact:
                outputs["2/D1"]=doc(B,effect="线索")
            rr=replay(steps,outputs)
            self.assertEqual("T-stall" in tags(rr[1],"原地打转"),not has_fact)

    def test_missing_citation_recovery_respects_actual_thought(self):
        for text,want in ((f"{A} opened as a village in 1998.",True),(f"I choose {A}; look for it.",False)):
            rr=replay([stage(1,A,text,[("1",f"{A} opened as a village in 1998.")])],
                      {"1/T":targets(A),"1/D1":doc(),"1/Q":q(A,discussed=[item(ids=(),basis="记忆或猜测")])})
            self.assertEqual("P2" in tags(rr[0],"有进展"),want)
            self.assertEqual("P1" in tags(rr[0],"有进展"),want)

    def test_prior_raw_documents_filter_scope_words_but_not_current(self):
        for prior in (True,False):
            steps=[stage(1,"records",docs=[("1","Zimbabwe hosts the event.")] if prior else []),
                   stage(2,"event Zimbabwe","Assume Zimbabwe.",[("2","Zimbabwe hosts the event.")] if not prior else [])]
            rr=replay(steps,{"2/Q":q(assumptions=[premise("Zimbabwe")])})
            self.assertEqual(rr[1]["q_verified"]["audit"]["premise_prior_doc_filtered"],int(prior))
            self.assertEqual("自加限定" in rr[1]["mechanisms"],not prior)

    def test_specific_date_candidate_filtered_when_question_asks_date(self):
        date="22 October 1962"
        for ask,want in (("Asked: the date of formation",True),("Asked: the name of the village",False)):
            conditions=[c if c["id"]!="A" else c|{"text":ask} for c in COND]
            rr=replay([stage(1,"events "+date,"Try "+date+".")],{"1/Q":q(assumptions=[premise(date)])},conditions)
            self.assertEqual(rr[0]["q_verified"]["audit"]["premise_answer_type_filtered"],int(want))

    def test_premise_path_exempts_grounded_not_memory_candidate(self):
        for grounded in (False,True):
            steps=[stage(1,A,"Assume Albania.",[("1",f"{A} was a village.")] if grounded else []),
                   stage(2,A+" Albania","Look at the archives.")]
            out={"1/T":targets(A),"1/Q":q(A,assumptions=[premise("Albania")]),"2/T":targets(A)}
            if grounded:
                out["1/D1"]=doc()
            rr=replay(steps,out)
            self.assertEqual("沿限定走" in rr[1]["mechanisms"],not grounded)

    def test_new_confirmation_comparison_is_local_to_each_step(self):
        from m21_metrics import incremental_confirmation
        diff={"object":A,"condition":"c1","step":1}
        left=[dict(step=i,ledger_after={"confirmed":[diff]}) for i in range(1,11)]
        right=[dict(step=i,ledger_after={"confirmed":[]}) for i in range(1,11)]
        self.assertEqual(incremental_confirmation(left,right),(9,10))
