import unittest

from ledger_v21 import finish_pipeline, run_chain
from rules_v212 import RuleSet, name_match, numeric_reference
from test_v21 import A, B, COND, LINK, PROMPTS, doc, item, q, stage, targets


def run(steps, outputs, *, rules=None, conditions=COND, label="关键线索"):
    calls=[]

    def judge(kind,prompt,body,slot):
        calls.append((kind,slot,body))
        return outputs.get(slot,{"T":targets("未知",None,()),"D":{"facts":[]},"Q":q(),"V":{}}[kind])

    case=dict(question="Identify the requested village.",conditions=conditions,answer_role="target",
              linked_roles=["district"],steps=steps)
    policy=rules or RuleSet()
    rows=run_chain(case,judge,PROMPTS,rules=policy)
    final=finish_pipeline({"trace":rows},lambda jobs:{j["key"]:label for j in jobs},rules={"trace":policy})
    return final["trace"],calls


def tags(row, mechanism):
    return [m["rule"] for m in row["mechanism_evidence"] if m["mechanism"]==mechanism]


class V212(unittest.TestCase):
    def test_citation_validates_against_bullets_after_intro(self):
        step=stage(1,A,"Placeholder",[("1",f"{A} opened the village in 1998.")])
        step["after"]=[dict(id="N1",text=f"The first document mentions {A}:"),
                       dict(id="N2",text="• Opened the village in 1998.")]
        rows,_=run([step],{"1/D1":doc(),"1/Q":q(A,discussed=[item()])})
        self.assertEqual(rows[0]["q_verified"]["discussed"][0]["evidence_ids"],["E1"])

    def test_missing_only_overlap_does_not_license_citation(self):
        step=stage(1,A,f"{A} is an option. Still need to find when the village opened in 1998.",
                   [("1",f"{A} opened the village in 1998.")])
        rows,_=run([step],{"1/D1":doc(),"1/Q":q(A,discussed=[item()])})
        self.assertEqual(rows[0]["q_verified"]["discussed"][0]["evidence_ids"],[])
        self.assertEqual(rows[0]["q_verified"]["audit"]["evidence_content_filtered"],1)

    def test_independent_citations_survive_merge_but_missing_one_does_not(self):
        step=stage(1,A,"Placeholder",[("1",f"{A} opened a village in 1998."),
                                     ("2",f"{A} purchased farmland in 2005."),
                                     ("3",f"{A} formally resigned in 2008.")])
        step["after"]=[dict(id="N1",text=f"{A}'s village opened in 1998."),
                       dict(id="N2",text="Purchased farmland in 2005."),
                       dict(id="N3",text="Still need to find out whether he resigned in 2008.")]
        rows,_=run([step],{**{f"1/D{i}":doc() for i in range(1,4)},
                          "1/Q":q(A,discussed=[item(ids=("E1",)),
                              item(A.lower(),ids=("E2","E3"),said_in="N2")])})
        items=rows[0]["q_verified"]["discussed"]
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]["evidence_ids"],["E1","E2"])
        self.assertEqual(items[0]["said_in"],"N1")
        self.assertEqual(rows[0]["q_verified"]["audit"]["evidence_content_filtered"],1)

    def test_behavior_bet_follows_prior_then_q_then_tool_order(self):
        named=[dict(object=x,role="target",conditions=["c1"]) for x in (B,A)]
        pair=targets(B)|{"targets":named}
        steps=[stage(i,A if i in (1,3) else f"{B} and {A}",f"Step {i}.") for i in range(1,5)]
        rows,_=run(steps,{"1/T":targets(A),"2/T":pair,"2/Q":q(B),
                          "4/T":pair,"4/Q":q(A)})
        self.assertEqual([r["bet"] for r in rows],[A,A,None,A])
        first,_=run([steps[1]],{"2/T":pair})
        self.assertEqual(first[0]["bet"],B)

    def test_name_matches_short_name_but_not_shared_titles(self):
        self.assertTrue(name_match("Sarah","Sarah O'Brien"))
        self.assertTrue(name_match("Sarah O’Brien","Sarah"))
        self.assertFalse(name_match("Prince Harry","Prince William"))
        self.assertFalse(name_match("Orin Vale","Orin Dorne"))

    def test_linked_conflict_remains_on_hypothesis(self):
        steps=[stage(1,A,f"{A} remains my candidate."),stage(2,LINK,f"{LINK} does not fit the location."),
               stage(3,A,f"Pursue {A} today.")]
        rows,_=run(steps,{"1/T":targets(A),"2/T":targets(LINK,"district",("c2",)),
                "2/Q":q(A,discussed=[item(LINK,action="只是提到",ids=(),
                                              conflict=dict(condition="c2",text="Does not fit the location."))]),
                "3/T":targets(A)})
        self.assertEqual(rows[1]["conflicts_open"][0]["hypothesis_bet"],A)
        self.assertEqual(tags(rows[2],"知错不改"),["a"])

    def test_single_empty_step_bridges_only_same_bet(self):
        steps=[stage(1,A,"Try A."),stage(2,A,"Try A again."),stage(3,"more context","Without a candidate."),
               stage(4,A,"Try the same entity on another point.")]
        rows,_=run(steps,{f"{i}/T":targets(A) for i in (1,2,4)})
        self.assertEqual([r["bet"] for r in rows],[A,A,None,A])
        self.assertEqual(tags(rows[3],"坚持无据候选"),["a"])

    def test_ungrounded_submission_has_c(self):
        rows,_=run([stage(1,"",text="No document yet.",answer=A)],{"1/Q":q(A)})
        self.assertEqual(rows[0]["next_move"]["type"],"submit_answer")
        self.assertIn("c",tags(rows[0],"坚持无据候选"))

    def test_rejecting_bystander_with_cited_fact_is_not_progress(self):
        steps=[stage(1,A,f"{B} founded a village, but it was not the required place.",
                     [("1",f"{B} founded a village.")])]
        rows,calls=run(steps,{"1/T":targets(A),"1/D1":doc(B,effect="线索"),
              "1/Q":q(A,discussed=[item(B,action="否定",reason="Wrong place")]),
              "1/V1":{"actually_rejected":True,"verdict":"成立","in_question":True}})
        self.assertIn("1/V1",[slot for _,slot,_ in calls])
        self.assertNotIn("P3",tags(rows[0],"有进展"))

    def test_only_new_bet_can_trigger_summary_submission(self):
        second=stage(2,"",f"Earlier results show {A} was a village.",answer=A)
        answer=q(A,discussed=[item(basis="以前结果",ids=())])
        outr={"2/Q":answer}
        read=stage(1,A,"Gather clues.",[("1",f"{A} was a village.")])
        for earlier,expected in ((A,False),(B,True)):
            rows,_=run([read,second],outr|{"1/Q":q(earlier),"1/D1":doc()})
            self.assertEqual("P5" in tags(rows[1],"有进展"),expected)

    def test_adopted_entity_requires_missing_clue_in_v1(self):
        for missing,variant,want in ((True,"V1",True),(False,"V1",False),(False,"V2",True)):
            with self.subTest(missing=missing,variant=variant):
                text=f"Still need to find when {A} resigned." if missing else "Try an unrelated query."
                steps=[stage(1,A,f"{A} is my candidate.",[("1",f"{A} submitted a resignation in 1982.")]),
                       stage(2,"another angle",text)]
                rows,_=run(steps,{"1/D1":doc(effect="线索"),"1/Q":q(A,discussed=[item(ids=())])},
                           rules=RuleSet(wider_o1=variant=="V2"))
                self.assertEqual(bool(tags(rows[0],"放过线索")),want)

    def test_numeric_answers_require_answer_hit(self):
        for x in ("47","1998-04-13","3 million",["47","047"]):
            self.assertTrue(numeric_reference(x))
        self.assertFalse(numeric_reference("Apollo 11"))
        steps=[stage(1,A,f"Think about {A}.",[("1",f"{A} was a village.")])]
        for label,want in (("关键线索",False),("命中答案",True)):
            rows,_=run(steps,{"1/D1":doc()},rules=RuleSet(numeric_answer=True),label=label)
            self.assertEqual(bool(tags(rows[0],"放过线索")),want)

    def test_v3_uses_same_candidates_and_subset_in_last_three_steps(self):
        steps=[stage(1,A+" opening",f"Start with {A}."),
               stage(2,B,f"Check {B}."),
               stage(3,A+" archives",f"Revisit {A}.")]
        rows,_=run(steps,{"1/T":targets(A,conditions=("c1","c2")),"2/T":targets(B),
                          "3/T":targets(A,conditions=("c1",))},rules=RuleSet(repeat_window=True))
        self.assertIn("T-repeat-window",tags(rows[2],"原地打转"))


if __name__=="__main__":
    unittest.main()
