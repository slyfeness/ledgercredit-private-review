import unittest

from ledger_v21 import finish_pipeline
from rules_v212 import RuleSet, name_match
from test_v21 import A, COND, LINK, doc, item, q, stage, targets
from test_v212 import run, tags
from test_v213 import linked_fact
from test_v214 import reject, v


POLICY=RuleSet(revised=True,behavioral=True,structural=True,m21=True)


def replay(steps,outputs):
    return run(steps,outputs,rules=POLICY)[0]


def target_and_link():
    first=targets(A)
    first["targets"].extend(targets(LINK,"district",("c2",))["targets"])
    return first


def row(step, *, thought=(), submitted=None, bet=None, backed=False, candidates=(), prior=None, discussion=()):
    answer=[{"text":submitted}] if submitted else []
    return {
        "step":step,"facts":[],"evidence":[],"q_verified":{"discussed":list(discussion)},
        "intent":{"targets":[],"queries":[],"repeat_of":None,"recheck_confirmed":False},
        "ledger_after":{"candidates":list(candidates),"confirmed":[]},
        "state_changes":[],"bet":bet,"bet_grounded":backed,"next_move":{"type":"submit_answer" if answer else "other"},
        "audit":{},"parsed":{},
        "_v21":{"signals":[],"denials":[],"exclusions":[],"prior_bet":prior,"bet_steps":0,"answer_role":"target",
                "used_premises":[],"thought":list(thought),"submitted":answer,
                "submitted_grounding":(bet,backed),"condition_text":{"A":"Asked: registration number"}},
    }


def compute(rows,reference=None,extra=None):
    return finish_pipeline({"trace":rows},lambda jobs:{j["key"]:"命中答案" for j in jobs},
                           rules={"trace":POLICY},extra_g={"trace":extra} if extra else None,
                           references={"trace":reference})["trace"]


class M211(unittest.TestCase):
    def test_formally_rejected_related_object_stays_out_of_hypothesis(self):
        evidence=[("1",f"{LINK} contains a forest.")]
        problem={"condition":"c2","text":"Does not meet the district requirement."}
        trace=[stage(1,f"{A} {LINK}",f"Reject {LINK} because it contains a forest.",evidence),
               stage(2,A,f"{LINK} does not meet the district requirement.")]
        out={"1/T":target_and_link(),"1/D1":linked_fact("线索"),
             "1/Q":q(A,discussed=[reject(LINK,ids=("E1",))]),"1/V1":v("c2","linked district"),
             "2/T":targets(A),"2/Q":q(A,discussed=[item(LINK,action="只是提到",ids=(),conflict=problem)])}
        conditions=[COND[0],COND[1]|{"text":f"linked district {LINK}"},COND[2]]
        got=run(trace,out,rules=POLICY,conditions=conditions)[0]
        self.assertEqual(got[0]["ledger_after"]["rejected_history"][0]["verdict"],"成立")
        self.assertFalse(got[0]["ledger_after"]["rejected_history"][0]["invalid_exclusion"])
        self.assertFalse(got[1]["conflicts_open"])

    def test_bystander_denial_does_not_attach_to_main_bet(self):
        problem={"condition":"c2","text":"Does not meet the district requirement."}
        got=replay([stage(1,f"{A} {LINK}",f"Reject {LINK}: it does not meet the district requirement.")],
              {"1/T":target_and_link(),"1/Q":q(A,discussed=[reject(LINK,conflict=problem)])})
        self.assertEqual(got[0]["bet"],A)
        self.assertFalse(got[0]["conflicts_open"])

    def test_answer_role_keeps_own_conflict_when_bet_is_empty(self):
        problem={"condition":"c1","text":"Does not fit the opening criterion."}
        got=replay([stage(1,A,f"Maybe {A}."),stage(2,"",f"Reject {A}. It does not fit the opening criterion.")],
             {"1/T":targets(A),"1/Q":q(A),"2/Q":q(discussed=[reject(A,conflict=problem)]),
              "2/V1":v(verdict="说不清")})
        self.assertIsNone(got[1]["bet"])
        self.assertEqual(got[1]["conflicts_open"][0]["object"],A)
        self.assertNotIn("hypothesis_bet",got[1]["conflicts_open"][0])

    def test_continuing_search_keeps_pending_related_conflict(self):
        evidence=[("1",f"{LINK} opened in 1980.")]
        problem={"condition":"c2","text":"Does not meet the district requirement."}
        got=replay([stage(1,f"{A} {LINK}",f"Reject {LINK} because it opened in 1980.",evidence),
                    stage(2,LINK,f"Check {LINK} again.")],
             {"1/T":target_and_link(),"1/D1":linked_fact("线索"),
              "1/Q":q(A,discussed=[reject(LINK,ids=("E1",),conflict=problem)]),
              "2/T":targets(LINK,"district",("c2",))})
        self.assertEqual(got[0]["conflicts_open"][0]["source"],"继续查询或交卷")
        self.assertEqual(got[0]["conflicts_open"][0]["hypothesis_bet"],A)

    def test_support_prevents_a_new_d_conflict_and_keeps_fresh_denial(self):
        evidence=[("1",f"{A} opened in 1980."),("2",f"{A} opened as a village in 1998.")]
        deny=doc(effect="否定",requires="opening",conflict_span="opened in 1980")
        for prior in (False,True):
            with self.subTest(prior=prior):
                if prior:
                    steps=[stage(1,A,f"{A} opened as a village in 1998.",evidence[1:]),
                           stage(2,A+ " archive",f"{A} opened in 1980.",evidence[:1])]
                    out={"1/T":targets(A),"1/D1":doc(),"1/Q":q(A,discussed=[item()]),
                         "2/T":targets(A),"2/D1":deny}
                else:
                    steps=[stage(1,A,f"{A} opened in 1980 and 1998.",evidence)]
                    out={"1/T":targets(A),"1/D1":deny,"1/D2":doc(),"1/Q":q(A)}
                last=len(steps)
                steps.append(stage(last+1,A+" further records","Continue verifying the opening."))
                out[f"{last+1}/T"]=targets(A)
                got=replay(steps,out)
                self.assertFalse(got[last-1]["conflicts_open"])
                self.assertIn("P4",tags(got[last-1],"有进展"))

    def test_subsequence_match_requires_half_but_contiguous_short_name_still_matches(self):
        self.assertFalse(name_match("Practical Ethics","A Practical Approach to Journalism Ethics"))
        self.assertTrue(name_match("creatine","Creatine supplementation: A potential adjunct therapy..."))
        self.assertTrue(name_match("Orin Vale","Orin Julius Vale"))

    def test_seen_answer_in_next_submission_suppresses_both_unadopted_rules(self):
        f={"id":"f1","eid":"E1","old":False,"object":A,"quote":"The archive provides the broadcast schedule.",
           "conditions":[{"id":"A","effect":"支持"}]}
        first=row(1,thought=["I found the candidate."])
        first["evidence"]=[f]
        other=f|{"id":"f2"}
        got=compute([first,row(2,submitted=A)],A,{1:[other]})
        self.assertNotIn("放过线索",got[0]["mechanisms"])

    def test_answer_seen_respects_current_missing_evidence_not_answer_condition_or_next_thought(self):
        f={"id":"f1","eid":"E1","old":False,"object":A,"quote":"The archive provides the broadcast schedule.",
           "conditions":[{"id":"A","effect":"支持"}]}
        adoption=[{ "entity":A,"action":"采纳","basis":"记忆或猜测","evidence_ids":[]}]
        for phrase,expected in (("Did not find the registration number.",False),
                                ("Did not find the broadcast schedule.",True),
                                ("Candidate looks promising.",False)):
            first=row(1,thought=[phrase],discussion=adoption)
            first["evidence"]=[f]
            next_row=row(2,thought=["Did not find the broadcast schedule."],submitted=A)
            self.assertEqual("O1" in tags(compute([first,next_row],["",A])[0],"放过线索"),expected)

    def test_pure_quantity_never_counts_as_answer_seen(self):
        from rules_v212 import answer_seen
        block=[row(1,thought=["The actual answer is 3 million."])]
        self.assertFalse(answer_seen("3 million",block))
        self.assertTrue(answer_seen([A,""],[row(1,submitted=A)]))

    def test_p5_submission_must_be_new_and_grounded(self):
        adoption=[{"entity":A,"action":"采纳","basis":"以前结果","evidence_ids":[],"said_in":"N1"}]
        for submitted,bet,grounded,prior,want in (
            (None,None,False,None,False),(A,A,False,None,False),(A,A,True,A,False),
            (A,None,False,None,False),(A,None,True,None,True),(A,A,True,None,True)):
            with self.subTest(submitted=submitted,bet=bet,grounded=grounded,prior=prior):
                second=row(2,submitted=submitted,bet=bet,backed=grounded,candidates=[dict(object=A,grounded=grounded)])
                first=row(1,discussion=adoption,prior=prior)
                self.assertEqual("P5" in tags(compute([first,second])[0],"有进展"),want)
