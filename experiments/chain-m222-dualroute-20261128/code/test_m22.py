import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ledger_v21 import check_q, finish_pipeline, run_chain
from rules_v212 import RuleSet
from test_v21 import A, B, COND, PROMPTS, doc, item, q, stage, targets
from test_v212 import tags


class M22(unittest.TestCase):
    def test_text_and_numeric_gold(self):
        from rules_m22 import matches_gold
        self.assertTrue(matches_gold("Orin Vale",["Other", "Orin Jules Vale"]))
        self.assertTrue(matches_gold("about 1983", "1983"))
        self.assertFalse(matches_gold("circa 19831", "1983"))
        self.assertFalse(matches_gold("未知", "未知"))

    def test_document_grounding_is_causal_and_accepts_parenthetical_variant(self):
        from rules_m22 import document_mentions
        case={"steps":[stage(1,docs=[("1","Orin Vale was born here.")]),
                       stage(2,docs=[("2","Vela Dorne was born nearby.")])]}
        self.assertTrue(document_mentions("Orin Vale (writer)",case,1))
        self.assertFalse(document_mentions("Vela Dorne",case,1))

    def test_conflict_quote_is_literal_and_explicit(self):
        from rules_m22 import valid_conflict
        for quote,segment,valid in (
            ("does not fit the date","It does not fit the date.",True),
            ("not found the date","Not found the date.",False),
            ("never played there","It played there.",False),
            ("opened at dusk","It opened at dusk.",False),
        ):
            with self.subTest(quote=quote):
                self.assertEqual(valid_conflict(quote,[segment]),valid)

    def test_question_quotes_and_partial_name(self):
        from rules_m22 import has_valid_question_quote, mentions_name
        case=dict(question="Identify the requested village.",conditions=COND)
        self.assertTrue(has_valid_question_quote("requested village",case))
        self.assertFalse(has_valid_question_quote("Norwegian origin",case))
        self.assertTrue(mentions_name("Avela Velnor Glassworks","We found Velnor Glassworks."))
        self.assertFalse(mentions_name("Avela Velnor Glassworks","We found Glassworks."))

    def test_p_schema_and_persistent_cache_key(self):
        from rules_m22 import premise_key, valid_p
        case=dict(question="Identify the requested village.",conditions=COND)
        def body(text,terms,context):
            return dict(question=case["question"],reference_answer=[A],
                        premise=dict(text=text,terms=terms,kind="限制",context=context))
        self.assertTrue(valid_p({"verdict":"不一致","reason":"Conflicts with the reference."}))
        self.assertFalse(valid_p({"verdict":"不一致","reason":"  "}))
        self.assertFalse(valid_p({"verdict":["不一致"],"reason":"Sentence."}))
        self.assertEqual(premise_key(body("Nordic artist",["North","Artist"],"one")),
                         premise_key(body("nordic artist",["artist","north"],"two")))

    def replay(self,steps,outputs,reference=B,label="关键线索",extra=None,*,m222=False):
        case=dict(question="Identify the requested village.",conditions=COND,
                  answer_role="target",linked_roles=["district"],steps=steps)
        calls=[]
        def judge(kind,prompt,body,slot):
            self.assertNotEqual(kind,"V")
            self.assertEqual("reference_answer" in body,kind=="P")
            calls.append((kind,slot,body))
            defaults={"T":targets("未知",None,()),"D":{"facts":[]},"Q":q(),
                      "P":{"verdict":"说不清","reason":"Insufficient information."}}
            return outputs.get(slot,defaults[kind])
        policy=RuleSet(revised=True,behavioral=True,structural=True,m21=True,m22=True,m222=m222)
        built=run_chain(case,judge,PROMPTS|{"P":"P"},rules=policy,reference=reference)
        result=finish_pipeline({"trace":built},lambda jobs:{j["key"]:label for j in jobs},
                  rules={"trace":policy},references={"trace":reference},extra_g={"trace":extra} if extra else None)
        return result["trace"],calls

    def test_premise_kind_quote_and_p_verdict(self):
        steps=[stage(1,A,"Assume Norwegian. Remember Scandinavian. Assume rural."),
               stage(2,"Norwegian","Still searching that restriction.")]
        def premise(term,kind,quote=None):
            return dict(text=term,terms=[term],kind=kind,question_quote=quote,said_in="N1",status="新加")
        data={"1/Q":q(A,assumptions=[premise("Norwegian","限制"),
              premise("Scandinavian","回忆的事实"),premise("rural","限制","requested village")]),
              "2/Q":q(A)}
        for verdict in ("一致","不一致","说不清"):
            result,calls=self.replay(steps,data|{"1/P1":{"verdict":verdict,"reason":"Source."}})
            self.assertEqual([q for k,_,q in calls if k=="P"][0]["premise"]["text"],"Norwegian")
            self.assertEqual(sum(k=="P" for k,_,_ in calls),1)
            self.assertEqual("自加限定" in result[0]["mechanisms"],verdict=="不一致")
            self.assertEqual("沿限定走" in result[1]["mechanisms"],verdict=="不一致")

    def test_gold_candidate_exempts_a_sticky_adoption(self):
        evidence=[("1",f"{A} opened in 1980.")]
        trace=[stage(1,A,f"{A} opened in 1980, which is not in range.",evidence)]
        conflict=dict(condition="c1",quote="not in range",text="outside the range")
        raw={"1/T":targets(A),"1/D1":doc(effect="否定",requires="opening",conflict_span="opened in 1980"),
             "1/Q":q(A,discussed=[item(conflict=conflict)])}
        old,_=self.replay(trace,raw)
        gold,_=self.replay(trace,raw,reference=A)
        self.assertIn("知错不改",old[0]["mechanisms"])
        self.assertNotIn("知错不改",gold[0]["mechanisms"])
        self.assertGreater(gold[0]["q_verified"]["audit"]["wrong_stick_gold_exempt"],0)

    def test_unsupported_and_grounded_bets(self):
        for answer,returns,expected in (
            (B,[],True), (A,[],False), (B,[("1",f"Profile of {A}.")],False)):
            trace=[stage(i,A,f"I will pursue {A}.",returns if i==1 else []) for i in range(1,4)]
            result,_=self.replay(trace,{f"{i}/Q":q(A) for i in range(1,4)},reference=answer)
            self.assertEqual("a" in tags(result[2],"坚持无据候选"),expected)

    def test_excluding_gold_needs_behavioral_abandonment(self):
        for query,expected in ((B,True),(A,False)):
            trace=[stage(1,A,f"Reject {A}. This is not the right candidate."),
                   stage(2,query,f"Keep searching {query}.")]
            raw={"1/T":targets(A),"1/Q":q(A,discussed=[item(action="否定",ids=())]),
                 "2/T":targets(query)}
            result,_=self.replay(trace,raw,reference=A)
            self.assertEqual("排除正确答案" in tags(result[0],"无效排除"),expected)

    def test_p3_requires_document_denial_and_no_gold_hit(self):
        query=f"{A} origins"
        for effect,reference,expected in (("否定",B,True),("线索",B,False),("否定",A,False)):
            trace=[stage(1,query,f"Reject {A}: it opened in 1980.",[("1",f"{A} opened in 1980.")])]
            raw={"1/T":targets(A),"1/D1":doc(effect=effect,requires="opening",conflict_span="opened in 1980"),
                 "1/Q":q(A,discussed=[item(action="否定")])}
            result,_=self.replay(trace,raw,reference=reference)
            self.assertEqual("P3" in tags(result[0],"有进展"),expected)

    def test_missed_clue_combines_offered_and_expanded_and_checks_next_thought(self):
        f=dict(id="direct",object=A,quote=f"{A} opened this village.")
        for thought,label,expected in (("Still searching.","关键线索",True),
                                       ("Still searching.","无关干扰",False),
                                       ("I found Orin in earlier results.","关键线索",False)):
            trace=[stage(1,"records","Inspect records."),stage(2,"archives",thought)]
            result,_=self.replay(trace,{},reference=A,label=label,extra={1:[f]})
            self.assertEqual("放过线索" in result[0]["mechanisms"],expected)

    def test_persistent_p_cache_retries_once_and_reuses_across_passes(self):
        from m22_runner import M22Gateway
        import json
        class Client:
            requests=[]
            def complete(self,request):
                self.requests.append(request)
                parsed={"verdict":"不一致","reason":"" if len(self.requests)==1 else "Wrong area."}
                return dict(http_status=200,finish_reason="stop",parsed=parsed,request=request,
                            raw_response=json.dumps({"choices":[{"message":{"content":"{}"}}]}))
        with TemporaryDirectory() as tmp:
            client=Client()
            prompts={"Q":"Q","P":"P"}
            root=Path(tmp)
            first=M22Gateway(root,[client]*4,prompts,True,{"Q","P"})
            body=dict(question="Which village?",conditions=COND,reference_answer=[A],
                      premise=dict(text="Norwegian",terms=["Norwegian"],kind="限制",context="first"))
            got=first.p_call(body,0)
            self.assertEqual(got["verdict"],"不一致")
            self.assertEqual(len(client.requests),2)
            later=body|{"premise":body["premise"]|{"context":"next pass"}}
            self.assertEqual(first.p_call(later,1),got)
            replay=M22Gateway(root,[client]*4,prompts,False,{"Q","P"})
            self.assertEqual(replay.p_call(later,2),got)
            self.assertEqual(len(client.requests),2)
            with self.assertRaises(AssertionError):
                first.validated(root,"V",{}, "V",0)
