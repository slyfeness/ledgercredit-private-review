"""Select the registered 40 unseen questions and 10 DSW seeds without model calls."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import random

from m2_cohort import (BCP_SPLIT, DSW, DSW_RUN, DSW_TEST, NAMES, NATURAL, SAGE_TEST, SOURCES,
                       candidate, digest, exclusion_sets, grade_natural, qid_of, select_review, stratified)
from run_v201 import read, save

COUNTS={"BCP":20,"SAGE":20,"DSW":10}
SEED=20261128
MANIFEST="BLIND50_COHORT_MANIFEST.json"
OVERLAP=dict(old50=0,prior60=0,bcp_test=0,sage_test=0,dsw_test=0)


def dsw_pick(paths,gold,sets,prior,used_seeds,rng):
    previous={r["trajectory_id"] for r in prior}
    questions={r["qid"] for r in prior}
    assert len(previous)==18 and len(questions)==9
    categories=defaultdict(list)
    for path in paths:
        qid=qid_of(path.name)
        if qid not in questions or path.name in previous:
            continue
        row=candidate("DSW",path,gold,None,sets)
        if row is None:
            continue
        verdict=read(DSW_RUN/"verdicts"/f"{path.name}.json")
        seed=verdict["seed"]
        if seed in used_seeds[qid]:
            continue
        row["generation_seed"]=seed
        category=(row["outcome"]=="C",row["steps"]>=10)
        categories[category].append(row)
    assert categories
    # Prefer 5 correct and 5 failed trajectories and 5 long and 5 short when available.
    assignments=[{(True,True):k,(True,False):5-k,(False,True):5-k,(False,False):k} for k in range(6)]
    rng.shuffle(assignments)
    assignments.sort(key=lambda q:max(q.values()))
    selected=[]
    for quota in assignments:
        if any(len(categories[k])<want for k,want in quota.items()):
            continue
        chosen=[]
        per_qid=Counter()
        for key,n in sorted(quota.items(),key=lambda k:len(categories[k[0]])):
            for _ in range(n):
                rest=[r for r in categories[key] if r not in chosen]
                row=min(rest,key=lambda x:per_qid[x["qid"]])
                chosen.append(row)
                per_qid[row["qid"]]+=1
        selected=chosen
        break
    if not selected:
        pool=[r for group in categories.values() for r in group]
        rng.shuffle(pool)
        mark=Counter()
        while len(selected)<10:
            row=min(pool,key=lambda r:(mark[r["outcome"]=="C"]+mark["long",r["steps"]>=10],mark["qid",r["qid"]]))
            selected.append(row)
            mark.update((row["outcome"]=="C",("long",row["steps"]>=10),("qid",row["qid"])))
            pool.remove(row)
    assert len(selected)==10
    assert all(r["qid"] in questions and r["trajectory_id"] not in previous and
               r["generation_seed"] not in used_seeds[r["qid"]] and r["qid"] not in sets["dev_dsw"] for r in selected)
    return selected


def prepare(root,dev,sage_dev,previous_path):
    rng=random.Random(SEED)
    sets=exclusion_sets(dev,sage_dev)
    prior=read(previous_path)["roster"]
    assert Counter(r["group"] for r in prior)=={"BCP":24,"SAGE":18,"DSW":18}
    prior_ids={r["trajectory_id"] for r in prior}
    prior_questions={r["question_sha256"] for r in prior}
    prior_dsw=[r for r in prior if r["group"]=="DSW"]
    old_dsw_seeds=defaultdict(set)
    for r in prior_dsw:
        rec=read(DSW_RUN/"verdicts"/f"{r['trajectory_id']}.json")
        assert rec["run_id"]==r["trajectory_id"] and str(rec["id"])==r["qid"]
        old_dsw_seeds[r["qid"]].add(rec["seed"])
    strict=sets|{"dev_bcp":sets["dev_bcp"]|{r["qid"] for r in prior if r["group"]=="BCP"},
                "dev_sage":sets["dev_sage"]|{i for r in prior if r["group"]=="SAGE" for i in r["source_ids"]},
                "dev_h":sets["dev_h"]|prior_questions}
    refs={g:read(NATURAL/"EVALUATION_ONLY"/f"{name}.json") for g,name in NAMES.items()}
    refs["DSW"]={str(row["id"]):row for row in read(DSW/"dedup-183955/PILOT_PRIVATE.json")}
    assert {r["qid"] for r in prior_dsw}==set(refs["DSW"])-sets["dev_dsw"]
    pool,shortages=[],{}
    for g,source in SOURCES.items():
        paths=sorted(p for p in source.iterdir() if "__rep" in p.name)
        assert len(paths)=={"BCP":1600,"SAGE":569,"DSW":128}[g]
        paths=[p for p in paths if p.name not in prior_ids]
        rng.shuffle(paths)
        if g=="DSW":
            pool.extend(dsw_pick(paths,refs[g],sets,prior_dsw,old_dsw_seeds,rng))
        else:
            selected,shortages[g]=stratified(g,paths,refs[g],grade_natural(g),strict,quota=5,allow_shortage=g=="SAGE")
            pool.extend(selected)
    manual,stability=select_review(pool,rng)
    inputs={g:{} for g in COUNTS}
    gold={g:{} for g in COUNTS}
    roster=[]
    for r in pool:
        g,tid=r["group"],r["trajectory_id"]
        assert tid not in prior_ids and r["question_sha256"] not in sets["dev_h"]
        if g=="BCP":
            assert r["qid"] in sets["train"] and r["qid"] not in sets["test"]|strict["dev_bcp"]
        elif g=="SAGE":
            assert not set(r["source_ids"]) & (sets["sage_ids"]|strict["dev_sage"])
            assert r["question_sha256"] not in sets["sage_h"]
        else:
            assert not set(r["source_ids"]) & (sets["dsw_ids"]|sets["dev_dsw"])
            assert r["question_sha256"] not in sets["dsw_h"]
            assert r["generation_seed"] not in old_dsw_seeds[r["qid"]]
        if g!="DSW":
            assert r["question_sha256"] not in prior_questions
        inputs[g][tid]=r["archive"]
        gold[g][tid]=r["gold"]
        roster.append({k:v for k,v in r.items() if k not in ("archive","gold")}|
                      dict(manual=tid in manual,stability=tid in stability,
                           subset="same_question_new_seed" if g=="DSW" else "unseen_question"))
    assert Counter(r["group"] for r in roster)==COUNTS
    assert Counter(r["subset"] for r in roster)=={"unseen_question":40,"same_question_new_seed":10}
    assert len({r["trajectory_id"] for r in roster})==50
    for g in ("BCP","SAGE"):
        assert len({r["question_sha256"] for r in roster if r["group"]==g})==20
        assert len({r["qid"] for r in roster if r["group"]==g})==20
    assert Counter(r["group"] for r in roster if r["stability"])=={"BCP":6,"SAGE":6,"DSW":6}
    assert Counter(r["group"] for r in roster if r["manual"])=={"BCP":4,"SAGE":3,"DSW":3}
    assert all(r["stability"] for r in roster if r["manual"])
    for name,data in (("INPUTS.internal.json",inputs),("GOLD.internal.json",gold)):
        save(root/name,data)
    save(root/MANIFEST,dict(assurance="code assertions completed",seed=SEED,roster=roster,counts=COUNTS,
         overlap=OVERLAP,dsw_natural_test_directory_opened=False,shortages=shortages,
         sage_source_identity=dict(native=sets["sage_native_id_columns"],derived="file-and-row plus normalized question"),
         exclusion_counts=dict(old50=50,prior60=60,bcp_test=166,sage_test=sets["sage_rows"],dsw_test=377),
         exclusion_sha256={name:digest(path) for name,path in dict(old50=dev,prior60=previous_path,
                           bcp_split=BCP_SPLIT,sage_test=SAGE_TEST,dsw_test=DSW_TEST,sage_dev=sage_dev).items()},
         sealed_sha256={n:digest(root/n) for n in ("INPUTS.internal.json","GOLD.internal.json")}))
    verify_seal(root)


def verify_seal(root):
    m=read(root/MANIFEST)
    assert m["seed"]==SEED and m["counts"]==COUNTS and m["overlap"]==OVERLAP
    assert len(m["roster"])==50 and m["dsw_natural_test_directory_opened"] is False
    assert all(digest(root/n)==sig for n,sig in m["sealed_sha256"].items())
    return m


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for key in ("root","dev","sage_dev","previous"):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    prepare(a.root,a.dev,a.sage_dev,a.previous)
