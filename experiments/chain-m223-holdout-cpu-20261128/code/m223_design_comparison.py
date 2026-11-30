"""Check the two pinned P3 diagnostic examples in the private replay."""
from argparse import ArgumentParser
from pathlib import Path

from m2_run import path_for
from m222_design271 import read_cases
from replay_v212 import rows
from run_v201 import read, save

TARGETS = {("dev50_new","BCP","598__rep1",1),
           ("dev50_new","SAGE","sage_train_3_02657__rep7",5)}


def compare(work, prior):
    cache = {}
    decisions = []
    before = read(prior / "DESIGN271_DIAGNOSTIC.json")["mechanisms"]["有进展"]
    report = read(work / "DESIGN271_DIAGNOSTIC.json")
    after = report["mechanisms"]["有进展"]
    for card, location in read_cases(work / "audit"):
        if card["mech"] != "有进展" or location not in TARGETS:
            continue
        batch, group, traj, step = location
        item = {}
        for name, root in (("m222",prior),("m223",work)):
            file = path_for(root/batch,(group,traj,"a"))
            if file not in cache:
                cache[file]={r["step"]:r for r in rows(file)}
            item[name]=[s["rule"] for s in cache[file][step]["mechanism_evidence"] if s["mechanism"]=="有进展"]
        assert card["verdict"] == "错" and "P3" in item["m222"], (location, item)
        decisions.append(dict(batch=batch,group=group,trajectory=traj,step=step,judgment=card["verdict"],**item))
    assert len(decisions) == len(TARGETS)
    report["p3_regression"] = dict(targets=decisions,
        false_progress_removed=all(not e["m223"] for e in decisions),
        reference_true_positives=dict(before=before["correct_still_triggered"],after=after["correct_still_triggered"],
                                     total=after["correct"]))
    save(work / "DESIGN271_DIAGNOSTIC.json",report)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("prior",type=Path)
    args = parser.parse_args()
    compare(args.work,args.prior)

