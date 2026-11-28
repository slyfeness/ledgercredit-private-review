"""Select the fixed M2.2 holdout without reading test examples."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import random

from m2_cohort import (BCP_SPLIT, DEV_DIGEST, DSW, DSW_RUN, DSW_TEST_DIGEST, NATURAL,
                       NAMES, SOURCES, digest, grade_natural, question_hash, qid_of,
                       select_review, stratified)
from m21_cohort import dsw_pick
from run_v201 import read, save

SEED=20261129
COUNTS={"BCP":20,"SAGE":20,"DSW":10}
MANIFEST="HOLDOUT50_COHORT_MANIFEST.json"
OVERLAP=dict(old50=0,prior60=0,dev50_new=0,bcp_test=0,sage_test=0,dsw_test=0)
SAGE_INDEX_FIELDS={"row_count","question_hashes","source_ids"}


def sage_test_identities(path):
    index=read(path)
    assert SAGE_INDEX_FIELDS<=index.keys() and index["row_count"]==1800
    assert all(isinstance(x,str) and len(x)==64 and int(x,16)>=0 for x in index["question_hashes"])
    hashes=set(index["question_hashes"])
    assert hashes and all(isinstance(x,str) for x in index["source_ids"])
    return hashes,set(index["source_ids"])


def prepare(root,project,sage_identity_index):
    rng=random.Random(SEED)
    old_path=project/"chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json"
    prior_path=project/"chain-m2freeze-blind-20261127/blind_run/BLIND_COHORT_MANIFEST.json"
    dev_path=project/"chain-m21-reverify-20261127/blind50_run/BLIND50_COHORT_MANIFEST.json"
    assert digest(old_path)==DEV_DIGEST
    old=read(old_path)
    prior_manifest,current_manifest=read(prior_path),read(dev_path)
    prior,dev=prior_manifest["roster"],current_manifest["roster"]
    block_hashes={question_hash(r["question"]) for data in old.values() for r in data.values()}
    assert sum(map(len,old.values()))==50 and len(prior)==60 and len(dev)==50
    assert prior_manifest["overlap"]["dsw_test"]==0 and current_manifest["overlap"]["dsw_test"]==0
    dsw_prior=[r for r in prior if r["group"]=="DSW"]
    old_ids={q for data in old.values() for q in data}
    prior_ids={r["trajectory_id"] for r in prior}
    dev_ids={r["trajectory_id"] for r in dev}
    assert not (old_ids & (prior_ids|dev_ids) or prior_ids & dev_ids)
    split=read(BCP_SPLIT)
    train,test=map(lambda k:set(map(str,split[k])),("train","test"))
    assert len(train)==664 and len(test)==166 and not train&test
    sage_h,sage_ids=sage_test_identities(sage_identity_index)
    proof=DSW/"dedup-183955/DEDUP_REPORT.json"
    dsw_test=read(proof)["sources"]["test_v1.jsonl"]
    assert dsw_test["rows"]==377 and dsw_test["sha256"]==DSW_TEST_DIGEST
    # The nine allowed DSW question identities already passed ID and normalized-text
    # exclusion in the sealed prior cohort. Test membership does not depend on seed.
    dsw_approved={r["qid"]:r["question_sha256"] for r in dsw_prior}
    assert len(dsw_approved)==9
    old_sage_path=project/"chain-generality-v16-20261126/retrieval_found/GOLD_SAGE.internal.json"
    gold_old=read(old_sage_path)["records"]
    old_sage_ids={str(r["source_id"]) for k,r in gold_old.items()
                  if any(k.endswith(q) or q.endswith(k) for q in old["SAGE7"])}
    assert len(old_sage_ids)==7
    used_seeds=defaultdict(set)
    for r in [*dsw_prior,*(r for r in dev if r["group"]=="DSW")]:
        assert dsw_approved[r["qid"]]==r["question_sha256"]
        verdict=read(DSW_RUN/"verdicts"/f"{r['trajectory_id']}.json")
        assert verdict["run_id"]==r["trajectory_id"] and str(verdict["id"])==r["qid"]
        used_seeds[r["qid"]].add(verdict["seed"])
    dsw_sets=dict(dev_h=block_hashes,dev_dsw={qid_of(q) for q in old["DSW7"]},dsw_ids=set(),dsw_h=set())
    non_dsw=[r for r in prior+dev if r["group"] in ("BCP","SAGE")]
    sets=dict(dev_h=block_hashes|{r["question_sha256"] for r in non_dsw},sage_ids=sage_ids,sage_h=sage_h,
        dev_sage=old_sage_ids|{i for r in non_dsw if r["group"]=="SAGE" for i in r["source_ids"]},
        train=train,test=test,dev_bcp={qid_of(q) for g in ("BCP10","V31") for q in old[g]}|
            {r["qid"] for r in non_dsw if r["group"]=="BCP"})
    refs={g:read(NATURAL/"EVALUATION_ONLY"/f"{name}.json") for g,name in NAMES.items()}
    refs["DSW"]={str(r["id"]):r for r in read(DSW/"dedup-183955/PILOT_PRIVATE.json")}
    selected,shortages=[],{}
    for g,path in SOURCES.items():
        records=sorted(p for p in path.iterdir() if "__rep" in p.name and p.name not in old_ids|prior_ids|dev_ids)
        rng.shuffle(records)
        if g=="DSW":
            selected.extend(dsw_pick(records,refs[g],dsw_sets,dsw_prior,used_seeds,rng))
        else:
            batch,shortages[g]=stratified(g,records,refs[g],grade_natural(g),sets,quota=5)
            selected.extend(batch)
    manual,_=select_review(selected,rng)
    stability=set()
    for group,threshold in (("BCP",10),("SAGE",8),("DSW",10)):
        by=[row for row in selected if row["group"]==group]
        rng.shuffle(by)
        used=set()
        for correct,long in ((True,False),(True,True),(False,False),(False,True)):
            avail=[r for r in by if r["trajectory_id"] not in stability]
            chosen=max(avail,key=lambda r:((r["outcome"]=="C")==correct,(r["steps"]>=threshold)==long,r["qid"] not in used))
            used.add(chosen["qid"])
            stability.add(chosen["trajectory_id"])
    ids={r["trajectory_id"] for r in selected}
    hits=dict(old50=len(ids&old_ids),prior60=len(ids&prior_ids),dev50_new=len(ids&dev_ids),
        bcp_test=sum(r["qid"] in test for r in selected if r["group"]=="BCP"),
        sage_test=sum(bool(set(r["source_ids"])&sage_ids or r["question_sha256"] in sage_h)
                      for r in selected if r["group"]=="SAGE"),
        dsw_test=sum(dsw_approved.get(r["qid"])!=r["question_sha256"] for r in selected if r["group"]=="DSW"))
    assert hits==OVERLAP and len(ids)==50
    for r in selected:
        g=r["group"]
        if g=="DSW":
            assert r["question_sha256"] not in block_hashes and r["generation_seed"] not in used_seeds[r["qid"]]
        else:
            assert r["question_sha256"] not in sets["dev_h"]
            assert r["qid"] not in sets["dev_bcp"] if g=="BCP" else not set(r["source_ids"])&sets["dev_sage"]
    assert Counter(r["group"] for r in selected)==COUNTS
    for g in ("BCP","SAGE"):
        assert len({r["question_sha256"] for r in selected if r["group"]==g})==20
        assert len({r["qid"] for r in selected if r["group"]==g})==20
    assert len({(r["qid"],r["generation_seed"]) for r in selected if r["group"]=="DSW"})==10
    inputs={g:{} for g in COUNTS}
    gold={g:{} for g in COUNTS}
    roster=[]
    for row in selected:
        g,tid=row["group"],row["trajectory_id"]
        inputs[g][tid]=row["archive"]
        gold[g][tid]=row["gold"]
        roster.append({k:v for k,v in row.items() if k not in ("archive","gold")}|
                      {"stability":tid in stability,"manual":tid in manual,
                       "subset":"same_question_new_seed" if g=="DSW" else "unseen_question"})
    for name,data in (("INPUTS.internal.json",inputs),("GOLD.internal.json",gold)):
        save(root/name,data)
    save(root/MANIFEST,dict(seed=SEED,roster=roster,counts=COUNTS,overlap=hits,shortages=shortages,
        test_payloads_opened=False,dsw_natural_test_directory_opened=False,
        exclusion_sha256={k:digest(p) for k,p in dict(old50=old_path,prior60=prior_path,dev50_new=dev_path,
                     bcp_split=BCP_SPLIT,sage_test_index=sage_identity_index,dsw_dedup_proof=proof).items()},
        sealed_sha256={n:digest(root/n) for n in ("INPUTS.internal.json","GOLD.internal.json")}))
    verify_seal(root)


def verify_seal(root):
    manifest=read(root/MANIFEST)
    assert manifest["overlap"]==OVERLAP and manifest["counts"]==COUNTS and manifest["seed"]==SEED
    roster=manifest["roster"]
    assert len(roster)==50 and manifest["test_payloads_opened"] is False
    assert manifest["dsw_natural_test_directory_opened"] is False
    assert Counter(r["group"] for r in roster if r["stability"])=={"BCP":4,"SAGE":4,"DSW":4}
    assert Counter(r["group"] for r in roster if r["manual"])=={"BCP":4,"SAGE":3,"DSW":3}
    assert set(manifest["sealed_sha256"])=={"INPUTS.internal.json","GOLD.internal.json"}
    assert all(digest(root/n)==sig for n,sig in manifest["sealed_sha256"].items())
    return manifest


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("project",type=Path)
    p.add_argument("sage_identity_index",type=Path)
    a=p.parse_args()
    prepare(a.root,a.project,a.sage_identity_index)
