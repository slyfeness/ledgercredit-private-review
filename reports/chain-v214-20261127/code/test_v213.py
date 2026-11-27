import unittest

from rules_v212 import RuleSet
from test_v21 import A, B, LINK, doc, item, q, stage, targets
from test_v212 import run, tags


def linked_fact(effect="否定"):
    payload=doc(LINK,"district",effect)
    payload["facts"][0]["conditions"]=[dict(id="c2",effect=effect,requires="modern",
                                            conflict_span="opened in 1980")]
    return payload


def replay(steps,calls,**cfg):
    return run(steps,calls,rules=RuleSet(revised=True,**cfg))


class V213(unittest.TestCase):
    def test_unseen_d_bystander_cannot_attach_conflict(self):
        row=stage(1,A,f"Search for {A}.",[("1",f"{LINK} opened in 1980.")])
        rows,_=replay([row],{"1/T":targets(A),"1/D1":linked_fact()})
        self.assertEqual(rows[0]["facts"][0]["conditions"][0]["effect"],"否定")
        self.assertEqual(rows[0]["conflicts_open"],[])

    def test_historical_link_alone_does_not_make_d_conflict_active(self):
        first=stage(1,LINK,f"Check the association with {LINK}.")
        second=stage(2,A,f"Search independently for {A}.",[("1",f"{LINK} opened in 1980.")])
        rows,_=replay([first,second],{"1/T":targets(LINK,"district",("c2",)),"1/Q":q(A),
                                      "2/T":targets(A),"2/D1":linked_fact()})
        self.assertEqual(rows[0]["linked"][0]["object"],LINK)
        self.assertEqual(rows[1]["conflicts_open"],[])

    def test_active_linked_discussion_can_attach_conflict(self):
        steps=[stage(1,A,f"Start with {A}."),
               stage(2,A,f"{LINK} does not match the required opening date."),
               stage(3,A+" documents",f"Continue checking {A}.")]
        conflict=dict(condition="c2",text="Does not match the opening date.")
        outs={"1/T":targets(A),"2/T":targets(A),"3/T":targets(A),
              "2/Q":q(A,discussed=[item(LINK,action="否定",ids=(),conflict=conflict)])}
        rows,_=replay(steps,outs)
        self.assertEqual(rows[1]["conflicts_open"][0]["hypothesis_bet"],A)
        self.assertEqual(tags(rows[2],"知错不改"),["a"])

    def test_verified_rejection_closes_conflict_and_blocks_reopening(self):
        steps=[stage(1,A,f"{A} does not match the required era."),
               stage(2,A,f"Rule out {A} because its era does not fit."),
               stage(3,A+" records",f"Revisit {A}."),stage(4,A+" registry",f"Continue with {A}.")]
        conflict=dict(condition="c1",text="Does not match the required era.")
        outs={f"{i}/T":targets(A) for i in range(1,5)}
        outs.update({"1/Q":q(A,discussed=[item(action="只是提到",ids=(),conflict=conflict)]),
                     "2/Q":q(discussed=[item(action="否定",ids=(),conflict=conflict)]),
                     "2/V1":{"actually_rejected":True,"verdict":"成立","in_question":True},
                     "3/Q":q(A,discussed=[item(action="只是提到",ids=(),conflict=conflict)])})
        rows,_=replay(steps,outs)
        self.assertTrue(rows[0]["conflicts_open"])
        self.assertTrue(any(x["type"]=="冲突解除" and x["reason"]=="已成立排除" for x in rows[1]["state_changes"]))
        self.assertTrue(all(not r["conflicts_open"] for r in rows[1:]))
        self.assertIn("b",tags(rows[3],"坚持无据候选"))

    def test_citation_excludes_all_discussed_names_but_keeps_condition_words(self):
        row=stage(1,A,"Placeholder",[("1",f"{A} attended with {B}."),("2",f"{A} worked as a professor.")])
        row["after"]=[dict(id="N1",text=f"{A} and {B} are possibilities."),
                      dict(id="N2",text="The professor role fits.")]
        rows,_=replay([row],{"1/T":targets(A),"1/D1":doc(),"1/D2":doc(),
             "1/Q":q(A,discussed=[item(ids=("E1","E2")),item(B,action="只是提到",ids=())])})
        self.assertEqual(rows[0]["q_verified"]["discussed"][0]["evidence_ids"],["E2"])
        self.assertEqual(rows[0]["q_verified"]["audit"]["evidence_content_filtered"],1)

    def test_p3_only_revises_previously_adopted_linked_object(self):
        first=stage(1,f"{A} and {LINK}",f"I adopt the link to {LINK}.")
        second=stage(2,A,f"Rule out {LINK}, which opened in 1980.",[("1",f"{LINK} opened in 1980.")])
        base={"1/T":targets(A)|{"targets":targets(A)["targets"]+targets(LINK,"district",("c2",))["targets"]},
              "2/T":targets(A),"2/D1":linked_fact(),
              "2/Q":q(A,discussed=[item(LINK,action="否定",reason="Wrong opening date")]),
              "2/V1":{"actually_rejected":True,"verdict":"成立","in_question":True}}
        for adopted in (False,True):
            with self.subTest(adopted=adopted):
                prior=q(A,discussed=[item(LINK,ids=(),basis="记忆或猜测")]) if adopted else q(A)
                rows,_=replay([first,second],base|{"1/Q":prior})
                self.assertEqual("P3" in tags(rows[1],"有进展"),adopted)

    def test_submission_uses_submitted_candidate_instead_of_search_bet(self):
        first=stage(1,B,f"{B} was the village.",[("1",f"{B} was the village.")])
        for answer,expected in ((B,False),(A,True)):
            with self.subTest(answer=answer):
                then=stage(2,A,f"Check {A} once more.",answer=answer)
                rows,_=replay([first,then],{"1/T":targets(B),"1/D1":doc(B),
                      "1/Q":q(B,discussed=[item(B)]),"2/T":targets(A),"2/Q":q(A)})
                self.assertEqual(rows[1]["bet"],A)
                self.assertEqual("c" in tags(rows[1],"坚持无据候选"),expected)

    def test_repeat_window_distinguishes_named_and_unknown_targets(self):
        for name,initial,now,expected in (("未知",("c1","c2"),("c2",),False),
                 ("未知",("c2",),("c2",),True),(A,("c1","c2"),("c2",),True)):
            with self.subTest(name=name,initial=initial,now=now):
                steps=[stage(1,A+" historical archives","First idea."),
                       stage(2,A+" municipal archives","Second idea.")]
                rows,_=replay(steps,{"1/T":targets(name,conditions=initial),"2/T":targets(name,conditions=now)},
                              repeat_window=True)
                self.assertEqual("T-repeat-window" in tags(rows[1],"原地打转"),expected)


if __name__=="__main__":
    unittest.main()
