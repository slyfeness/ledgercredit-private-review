import unittest

from ledger_v21 import finish_pipeline, run_chain
from rules_v212 import RuleSet
from test_v21 import A, B, COND, PROMPTS, doc, item, q, stage, targets
from test_v212 import run, tags
from test_v214 import reject, v
from upstream_v214 import expanded_g_pool, merge_linked_roles


POLICY=RuleSet(revised=True,behavioral=True,structural=True)


def replay(steps,calls,label="关键线索"):
    return run(steps,calls,rules=POLICY,label=label)


class Structural(unittest.TestCase):
    def test_r0_orphan_roles_merge_without_changing_conditions(self):
        case=dict(answer_role="target",linked_roles=["district"],conditions=[
            *COND,dict(id="c3",text="named publication",role="publication")])
        actual=merge_linked_roles(case)
        self.assertEqual(actual["linked_roles"],["district","publication"])
        self.assertEqual(actual["conditions"],case["conditions"])
        self.assertEqual(case["linked_roles"],["district"])

    def test_ellipsis_segments_match_in_order_and_rescue_only_exact_text(self):
        step=stage(1,A,"Search again.",[("7",f"{A} created the show on a small network from 1997 to 2014.")])
        for text,want in (("created the show... from 1997 to 2014",True),
                          ("created the show … from 1997 to 2014",True),
                          ("from 1997 to 2014...created the show",False),
                          ("created the series...from 1997 to 2014",False)):
            with self.subTest(text=text):
                d=doc(effect="否定",requires="2000s",conflict_span=text)
                rows,_=replay([step],{"1/D1":d})
                f=rows[0]["facts"][0]
                self.assertEqual(f["conditions"][0]["effect"],"否定" if want else "线索")
                self.assertEqual(rows[0]["audit"]["ellipsis_denials_restored"],int(want))

    def test_unknown_author_binds_document_default_and_confirms_cross_role(self):
        row=stage(1,A,f"{A} was a village.",[("1",f"{A} was a village.")])
        for obj,anon in (("the author",True),(A,False)):
            with self.subTest(obj=obj):
                out={"1/D1":doc(obj,role="district"),"1/Q":q(A,discussed=[item()])}
                rows,_=replay([row],out)
                f=rows[0]["facts"][0]
                self.assertEqual(f.get("anonymous_default",False),anon)
                self.assertEqual(f["conditions"][0]["effect"],"支持" if anon else "线索")
                self.assertEqual("P2" in tags(rows[0],"有进展"),anon)
                self.assertEqual(rows[0]["audit"]["anonymous_cross_role_exempt"],int(anon))

    def test_short_mentioned_name_recovers_new_or_prior_evidence(self):
        full="Deren Marlow Ryn"
        short="Deren Ryn"
        steps=[stage(1,"reading","Go on.",[("1",f"{full} was a village.")]),
               stage(2,"archives",f"Look again at {short}.",[("2",f"{full} lived nearby.")])]
        rows,_=replay(steps,{"1/D1":doc(full,effect="线索"),"2/D1":doc(full,effect="线索")})
        self.assertEqual(len(rows[1]["evidence"]),2)
        self.assertEqual(rows[1]["audit"]["choose_facts_name_match"],2)

    def test_d_support_rebuts_rejection_unless_valid_denial_exists(self):
        step=stage(1,A,f"Reject {A} though it was a village.",
                   [("1",f"{A} was a village."),("2",f"{A} was never a village.")])
        for denied in (False,True):
            with self.subTest(denied=denied):
                out={"1/T":targets(A),"1/D1":doc(),"1/Q":q(A,discussed=[reject(ids=("E1",))]),
                     "1/V1":v()}
                if denied:
                    out["1/D2"]=doc(effect="否定",requires="village",conflict_span="never a village")
                rows,_=replay([step],out)
                self.assertEqual("D-支持反驳" in tags(rows[0],"无效排除"),not denied)
                self.assertEqual("P3" in tags(rows[0],"有进展"),denied)

    def test_expanded_g_unoffered_and_answer_sentence_only_emit_on_answer_hit(self):
        def judge(kind,prompt,body,slot):
            out={"1/D1":doc(B),"1/D2":{"facts":[]},"1/Q":q()}
            return out.get(slot,{"T":targets("未知",None,()),"Q":q(),"D":{"facts":[]},"V":{}}[kind])

        step=stage(1,A,"",[("1",f"{B} lived in a village."),("2",f"{A} opened a village. {A} lived in it.")])
        case=dict(question="Identify the village.",conditions=COND,answer_role="target",linked_roles=["district"],steps=[step])
        history=run_chain(case,judge,PROMPTS,rules=POLICY)
        self.assertEqual(history[0]["evidence"],[])
        facts=expanded_g_pool(case,A,history)
        self.assertEqual([row["source"] for row in facts[1]],["未送 Q 的 D 支持","答案句直扫"])
        self.assertEqual(len(facts[1][1]["sent_ids"]),2)
        for label,want in (("命中答案",True),("关键线索",False)):
            result=finish_pipeline({"trace":history},lambda jobs:{j["key"]:label for j in jobs},
                                   rules={"trace":POLICY},extra_g={"trace":facts})
            self.assertEqual("O1-未送Q命中答案" in tags(result["trace"][0],"放过线索"),want)
        for ref in ("3992","1998-04-13","3 million"):
            self.assertFalse(any(f["source"]=="答案句直扫" for f in expanded_g_pool(case,ref,history)[1]))


if __name__=="__main__":
    unittest.main()
