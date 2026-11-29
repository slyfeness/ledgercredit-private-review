"""Synthetic checks for the existing-pool export and its three offline scorers."""
import unittest

from m222_score_recall import score as recall
from m223_bootstrap import score as precision
from m223_holdout_export import (assert_raw, choose_recall, exclude_pool, permitted_events,
                                 precision_card, raw_actor, recall_md)
from m223_score_p import score as score_p
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory


class Cohort(unittest.TestCase):
    def test_precise_audit_exclusion_and_all_manual_steps(self):
        pool={}
        for batch,n in (("old50",50),("prior60",60),("dev50_new",50)):
            for i in range(n):
                g="BCP10" if batch=="old50" and i<10 else "SAGE"
                pool[batch,g,str(i)]={}
        ideal={k for k in pool if k[1]=="BCP10"}
        manual={k for k in pool if k[0]!="old50" and int(k[-1])<10}
        scope=("prior60","SAGE","10")
        banned={(*scope,s,"有进展") for s in range(271)}
        kept=exclude_pool(pool,ideal,manual,banned)
        self.assertEqual(len(kept),130)
        self.assertFalse(kept.keys()&(ideal|manual))
        good=(*scope,1,"改正")
        events=[{"key":(*scope,1,"有进展")},{"key":good}]
        self.assertEqual(permitted_events(events,banned),[{"key":good}])
        with self.assertRaises(AssertionError):
            permitted_events(events+events,banned)

    def test_recall_prioritizes_overlap_and_balances_only_ties(self):
        items={}
        overlap={}
        for grp in ("BCP","SAGE","DSW"):
            for n in range(8):
                key=("prior60",grp,str(n))
                items[key]=dict(dataset=grp,effective_status="CWN"[n%3],chain=[n]*n)
                overlap[key]=int(n>4)
        chosen=choose_recall(items,overlap)
        self.assertEqual(chosen,choose_recall(items,overlap))
        self.assertEqual(sum(overlap[k] for k in chosen),0)
        self.assertEqual(Counter(k[1] for k in chosen),{"BCP":4,"SAGE":3,"DSW":3})


class Blind(unittest.TestCase):
    def test_no_nested_machine_fields_in_json_or_markdown(self):
        case={"question":"Which fiction?", "conditions":[{"id":"A","text":"Name","role":"test"}],
              "mechanisms":["internal"],"steps":[{"step":1,"query":["fiction"],"ledger":{"private":True},
                  "docs":[{"doc":"A","text":"Raw doc","mechanism":"forbidden","g":"marker"}],
                  "before":[{"id":"N1","text":"Looking","q":"marker"}],"answer":[{"text":"Result","ledger":{}}]}]}
        raw=raw_actor(case,"Result")
        self.assertEqual(raw["steps"][0]["docs"],[{"doc":"A","text":"Raw doc"}])
        self.assertEqual(raw["conditions"],[{"id":"A","text":"Name"}])
        self.assertNotIn("marker",recall_md(raw,"recall_01"))
        raw["steps"][0]["docs"][0]["text"]={"m2":"leak"}
        with self.assertRaises(AssertionError):
            assert_raw(raw)

    def test_card_format_preserves_relevant_fact_and_g(self):
        card=dict(key=("prior60","SAGE","fixture",1,"有进展"),id="01",reference_answer="Entity",
                  final_answer="Answer",question="Question",conditions=[{"id":"A","text":"Name"}],
                  previous_queries=[],query=["Query"],thought="Reader thought",rule=[{"rule":"P3"}],
                  ledger={"bet":"Entity"},
                  facts=[dict(id="1.1.1",object="Entity",role="name",source_step=1,
                              conditions=[{"id":"A","effect":"支持"}],g="关键线索",quote="Exact quote.")])
        rendered=precision_card(card)
        self.assertIn("## 有进展-01 | prior60/SAGE/fixture s1",rendered)
        self.assertIn("G=关键线索: Exact quote.",rendered)


class Scorers(unittest.TestCase):
    def test_p_agreement_and_confusion(self):
        out=score_p([dict(p_id="01",verdict="一致"),dict(p_id="02",verdict="说不清")],[
            dict(p_id="01",correct="1",expected_verdict=""),
            dict(p_id="02",correct="错",expected_verdict="不一致")])
        self.assertEqual(out["agreement"],.5)
        self.assertEqual(out["human_by_judge"]["不一致"]["说不清"],1)

    def test_recall_reports_submechanisms_separately(self):
        names=["知错不改","坚持无据候选","沿限定走"]
        with TemporaryDirectory() as home:
            labels=Path(home)/"labels.tsv"
            labels.write_text("trajectory\tstep\tmechanism\n"+"".join(
                f"recall_01\t1\t{x}\n" for x in names),encoding="utf8")
            report=recall(labels,{"recall_01":{"steps":[{"step":1,
                "A":{"mechanisms":[names[0]]},"B":{"mechanisms":names[:2]}}]}})
        self.assertEqual(report["B"]["走错路组"]["recall"],2/3)
        self.assertEqual([report["B"][n]["recall"] for n in names],[1,1,0])

    def test_precision_clusters_by_trajectory_and_excludes_uncertain(self):
        examples=[dict(mechanism="有进展",id=str(i),batch="prior60",group="SAGE",
                    trajectory_id=str(i//2)) for i in range(3)]
        judgements=[dict(mech="有进展",id=str(i),verdict=v) for i,v in enumerate(("对","错","存疑"))]
        result=precision(examples,judgements)["有进展"]
        self.assertEqual((result["n"],result["uncertain"],result["clusters"]),(2,1,1))
        self.assertEqual(result["ci95"],[.5,.5])
        self.assertEqual(result["threshold"],.75)


class FrozenProjection(unittest.TestCase):
    def test_load_frozen_case_and_apply_both_route_projections(self):
        from unittest.mock import patch
        import m223_holdout_export as export
        case=dict(question="Which object?",conditions=[],steps=[
            dict(step=1,query=[],docs=[],after=[{"text":"Checking."}],answer=[{"text":"Fiction"}])])
        chain=[dict(step=1,mechanisms=["有进展"],mechanism_evidence=[
            dict(mechanism="有进展",rule="P3")],intent={"queries":[]},bet=None)]
        inputs=({("BCP10","fixture"):case},{"BCP10":{"fixture":"Fiction"}},Path("archive"),{})
        with patch.object(export,"DESIGN",("old50",)), patch.object(export,"design_inputs",return_value=inputs), \
                patch.object(export,"rows",return_value=chain), \
                patch.object(export,"frozen_outcomes",return_value=[("old50",{("BCP10","fixture"):"C"})]):
            pool, ideal, manual=export.load_pool(Path("project"),Path("calibration"),Path("work"))
        self.assertEqual(ideal,{("old50","BCP10","fixture")})
        self.assertFalse(manual)
        row=pool["old50","BCP10","fixture"]
        self.assertEqual(row["a"][0]["mechanisms"],[])
        self.assertEqual(row["b"][0]["mechanisms"],["有进展"])

