import unittest

from rules_v212 import RuleSet
from test_v21 import A, B, LINK, doc, item, q, stage, targets
from test_v212 import run, tags
from test_v213 import linked_fact


def replay(steps,calls,label="关键线索"):
    return run(steps,calls,rules=RuleSet(revised=True,behavioral=True),label=label)


def v(cond="c1",quote="opened as a village",verdict="成立",actual=True):
    return dict(actually_rejected=actual,verdict=verdict,criterion=quote,
                condition_id=cond,condition_quote=quote,in_question=True)


def reject(obj=A,**extra):
    fields=dict(ids=(),reason="The village criterion does not match.",action="否定")
    return item(obj,**(fields|extra))


class V214(unittest.TestCase):
    def test_continuing_search_opens_conflict_without_rejecting(self):
        first=stage(1,A,f"Rule out {A} as a village.")
        later=stage(2,A+" records",f"Keep searching for {A}.")
        rows,calls=replay([first,later],{"1/T":targets(A),"2/T":targets(A),
                            "1/Q":q(A,discussed=[reject()])})
        self.assertEqual(rows[0]["ledger_after"]["rejected"],[])
        self.assertEqual(rows[0]["conflicts_open"][0]["object"],A)
        self.assertEqual(rows[0]["bet"],A)
        self.assertFalse(any(kind=="V" for kind,_,_ in calls))

    def test_behavior_overrides_v_actual_and_checks_next_submission(self):
        first=stage(1,A,f"Rule out {A} as a village.")
        out={"1/T":targets(A),"1/Q":q(A,discussed=[reject()]),
             "1/V1":v(verdict="不成立",actual=False)}
        for answer,abandoned in ((B,True),(A,False)):
            with self.subTest(answer=answer):
                rows,_=replay([first,stage(2,"","Final answer",answer=answer)],out)
                self.assertEqual(rows[0]["ledger_after"]["rejected"],[A] if abandoned else [])
                self.assertEqual(bool(tags(rows[0],"无效排除")),abandoned)

    def test_v_quote_and_role_checks_have_separate_counters(self):
        row=stage(1,f"{A} and {LINK}",f"Rule out {LINK}. It opened in 1980.",
                  [("1",f"{LINK} opened in 1980.")])
        out={"1/T":targets(A),"1/D1":linked_fact(),
             "1/Q":q(A,discussed=[reject(LINK,ids=("E1",))])}
        for decision,quote_bad,role_bad in (
            (v("c2","unrelated invention"),1,0),(v("c2",None),1,0),
            (v("c1","opened as a village"),0,1),(v("c2","linked district"),0,0)):
            with self.subTest(decision=decision):
                rows,_=replay([row],out|{"1/V1":decision})
                audit=rows[0]["q_verified"]["audit"]
                self.assertEqual(audit["v_quote_mismatch"],quote_bad)
                self.assertEqual(audit["v_role_mismatch"],role_bad)
                self.assertEqual(bool(tags(rows[0],"无效排除")),bool(quote_bad or role_bad))

    def test_answer_hit_exclusion_removes_only_its_p3(self):
        row=stage(1,A,f"Reject {A}; it opened as a village.",[("1",f"{A} opened as a village.")])
        out={"1/T":targets(A),"1/D1":doc(),"1/Q":q(A,discussed=[reject(ids=("E1",))]),"1/V1":v()}
        for label,fires in (("命中答案",True),("关键线索",False)):
            with self.subTest(label=label):
                rows,_=replay([row],out,label)
                self.assertEqual("G-命中答案" in tags(rows[0],"无效排除"),fires)
                self.assertEqual("P3" in tags(rows[0],"有进展"),not fires)

    def test_exclusion_closes_answer_conflicts_only(self):
        for obj,role,cid,close in ((A,"target","c1",True),(LINK,"district","c2",False)):
            with self.subTest(obj=obj):
                conflict=dict(condition=cid,text="Does not fit the opening criterion.")
                steps=[stage(1,f"{A} {obj}",f"{obj} does not fit."),
                       stage(2,A,f"Rule out {obj}; it opened in 1980.",[("1",f"{obj} opened in 1980.")]),
                       stage(3,A if obj!=A else B,"Continue searching.")]
                d=doc(effect="线索") if obj==A else linked_fact()
                out={"1/T":targets(A),"1/Q":q(A,discussed=[
                     item(obj,action="只是提到",ids=(),conflict=conflict)]),
                     "2/T":targets(A),"2/D1":d,"2/Q":q(A,discussed=[reject(obj,ids=("E1",),conflict=conflict)]),
                     "2/V1":v(cid,"opened as a village" if close else "linked district"),
                     "3/T":targets(A if obj!=A else B)}
                rows,_=replay(steps,out)
                self.assertEqual(bool(rows[1]["conflicts_open"]),not close)
                self.assertEqual(rows[1]["q_verified"]["audit"]["closed_by_valid_rejection"],int(close))
                if not close:
                    self.assertEqual(rows[1]["conflicts_open"][0]["hypothesis_bet"],A)
                    self.assertIn("a",tags(rows[2],"知错不改"))

    def test_same_step_conflict_and_adoption_fires_c(self):
        row=stage(1,A,f"{A} does not match the date but I accept it.")
        out={"1/T":targets(A),"1/Q":q(A,discussed=[item(ids=(),conflict={
             "condition":"c1","text":"Does not match the date."})])}
        rows,_=replay([row],out)
        self.assertIn("c-圆过去",tags(rows[0],"知错不改"))
        self.assertEqual(rows[0]["conflicts_open"][0]["condition"],"c1")

    def test_reuse_unsupported_rejection_and_old_conflict_fires_d(self):
        first=stage(1,A,f"Rule out {A} as a village.")
        middle=stage(2,B,f"Check {B}.")
        out={"1/T":targets(A),"1/Q":q(A,discussed=[reject()]),"1/V1":v(),"2/T":targets(B),
             "3/T":targets(A),"3/Q":q(A,discussed=[item(ids=())])}
        for supported in (False,True):
            data=[("1",f"{A} was documented as a village.")] if supported else []
            third=stage(3,A,f"Accept {A} again.",data)
            rows,_=replay([first,middle,third],out|({"3/D1":doc()} if supported else {}))
            self.assertEqual("d-重用已弃" in tags(rows[2],"知错不改"),not supported)
        steps=[stage(1,A,f"{A} does not fit the required era."),
               stage(2,A+" era records",f"I accept {A}.",answer=A)]
        outs={"1/T":targets(A),"1/Q":q(A,discussed=[
              item(action="只是提到",ids=(),conflict=dict(condition="c1",text="Does not fit the era."))]),
              "2/T":targets(A)}
        rows,_=replay(steps,outs)
        self.assertIn("d-无支持硬用冲突对象",tags(rows[1],"知错不改"))

    def test_linked_p4_verification_keeps_conflict_open(self):
        steps=[stage(1,f"{A} {LINK}",f"Check {LINK}'s opening.",[("1",f"{LINK} opened in 1980.")]),
               stage(2,LINK+" more records",f"Continue verifying {LINK}.")]
        roles=targets(A)["targets"]+targets(LINK,"district",("c2",))["targets"]
        out={"1/T":targets(A)|{"targets":roles},"1/D1":linked_fact(),
             "2/T":targets(LINK,"district",("c2",))}
        rows,_=replay(steps,out)
        self.assertIn("P4",tags(rows[0],"有进展"))
        self.assertTrue(rows[1]["conflicts_open"])
        self.assertEqual(rows[1]["conflicts_open"][0]["hypothesis_bet"],A)

    def test_named_target_premise_and_submission_q_bet_priority(self):
        prior=stage(1,A,"First check.",[("1",f"{LINK} opened in 1980.")])
        target=stage(2,LINK,f"Find information about {LINK}.",[("1",f"{LINK} opened in 1980.")])
        data={"2/T":targets(LINK,"district",("c2",)),"1/D1":linked_fact("线索"),"2/D1":linked_fact("线索")}
        for earlier in (False,True):
            rows,_=replay(([prior] if earlier else [])+[target],data)
            self.assertEqual(any(p["source"]=="T-target" for p in rows[-1]["premises_active"]),not earlier)
        first=stage(1,B,f"{B} was the village.",[("1",f"{B} was the village.")])
        last=stage(2,A,f"I submit {A}.",answer=f"{A}. Comparison with {B}.")
        rows,_=replay([first,last],{"1/T":targets(B),"1/D1":doc(B),"1/Q":q(B,discussed=[item(B)]),
                                   "2/T":targets(A),"2/Q":q(A)})
        self.assertIn("c",tags(rows[1],"坚持无据候选"))


if __name__=="__main__":
    unittest.main()
