"""Join frozen V31 Stage identities to the raw round IDs archived with v16.3."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

from run_v201 import read,save


def main(a):
    sealed=read(a.work/"CHAIN_REPLAY.json")
    assert sealed["inconsistencies"]==0 and [r["stages"] for r in sealed["chains"].values()]==[200,463,96]
    assert read(a.work/"G_REPLAY.json")["inconsistent_g"]==0
    sys.path.insert(0,str(a.scripts.resolve()))
    import aggregate_full as frozen
    import render_b_direction_v2 as directions
    assert Path(frozen.__file__).resolve().parent==a.scripts.resolve()
    assert Path(directions.__file__).resolve().parent==a.scripts.resolve()

    source=read(a.labels.with_name("SOURCES.json"))
    labels=frozen.indexed(frozen.json_lines(a.labels),a.labels.name)
    assert len(labels)==source["stages_copied"]
    assert all(k[0]=="BrowseCompPlus" for k in labels)
    chosen=frozen.indexed((x for x in frozen.csv_rows(a.scripts/"BrowseCompPlus/SELECTION.csv")
                          if frozen.key(x) in labels),"SELECTION.csv")
    assert set(chosen)==set(labels)
    ledger=frozen.branch_ledger(labels)
    by_id=frozen.indexed((x for x in frozen.json_lines(a.index) if frozen.key(x) in labels),a.index.name)
    assert set(by_id)==set(labels)
    controls=frozen.indexed((x for x in frozen.csv_rows(a.controls) if frozen.key(x) in labels),a.controls.name)
    rows=read(a.input)["V31"]
    rounds={t:{v["round_id"]:v["step"] for v in r["steps"]} for t,r in rows.items()}
    assert len(source["step_counts"])==len(rounds)==26
    assert dict(Counter(t for _,t,_ in labels))==source["step_counts"]
    assert all(len(v)==len(rows[t]["steps"]) for t,v in rounds.items())

    aligned=[]
    for key,lab in labels.items():
        frozen.validate_record(lab,chosen[key],ledger[key],"v20.1 offline comparison")
        ev=by_id[key]
        stage=ev["frozen_stage"]
        dataset,tid,sid=key
        assert stage["stage_id"]==sid and stage["round"] in rounds[tid],(tid,sid,stage["round"])
        assert not ev.get("errors"),(tid,sid)
        assert stage["cut_char"]==0 and not stage["retained_ids"],(tid,sid)
        direction=directions.direction(lab["original"],ledger[key]) if lab["class"]=="B" else ""
        assert key not in controls or controls[key]["direction"]==direction
        truth=("C" if direction==directions.DIRECTIONS[0] else
               "R" if lab["class"]=="A" and lab["subtype"]=="绕过" else "K")
        ctrl=controls.get(key)
        net=Fraction(ctrl["net_4_scale"]) if ctrl and ctrl["net_4_scale"] else None
        aligned.append(dict(dataset=dataset,trajectory_id=tid,stage_id=sid,round=stage["round"],
                            step=rounds[tid][stage["round"]],truth=truth,original=lab["original"],
                            category=lab["class"],subtype=lab["subtype"],direction=direction,
                            control_net_4=str(net) if net is not None else None,
                            strong_necessary=truth=="C" and net is not None and net>=2))
    assert len(aligned)==len({(r["trajectory_id"],r["step"]) for r in aligned})
    save(a.work/"V31_ALIGNED.json",dict(items=aligned,annotation_count=len(labels),
         labels_sha256=sha256(a.labels.read_bytes()).hexdigest(),
         alignment_rule="V31 EVIDENCE_INDEX 的 frozen_stage.round → v16.3 归档 round_id，且原始 cut_char=0",
         source_paths=[str(x.resolve()) for x in (a.labels,a.index,a.controls,a.scripts/"BRANCH_VALIDITY_V2.csv")]))
    print(dict(trajectories=len(rounds),annotation_stages=len(aligned),
               truth=dict(Counter(x["truth"] for x in aligned))))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for value in ("work","input","labels","scripts","index","controls"):
        p.add_argument("--"+value,type=Path,required=True)
    main(p.parse_args())
