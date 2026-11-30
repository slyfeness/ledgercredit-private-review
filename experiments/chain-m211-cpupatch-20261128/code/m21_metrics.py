"""Use the official scoring role for every result and compute paired consistency."""
import importlib.util
from pathlib import Path

from ledger_v201 import norm
from stability_v201 import core_ledger

OFFICIAL=Path(__file__).resolve().parent.parent/"reference"/"score_ruler.py"
_spec=importlib.util.spec_from_file_location("official_score_ruler",OFFICIAL)
score_ruler=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score_ruler)


def incremental_confirmation(first,second):
    def added(row):
        return {(norm(x["object"]),x["condition"]) for x in row["ledger_after"]["confirmed"]
                if x["step"]==row["step"]}
    count=total=0
    for a,b in zip(first,second,strict=True):
        assert a["step"]==b["step"]
        total+=1
        count+=added(a)==added(b)
    return count,total


def agreement(first,second):
    pairs=list(zip(first,second,strict=True))
    assert all(a["step"]==b["step"] for a,b in pairs)
    return dict(steps=len(pairs),
                role=sum(score_ruler.role(a["mechanisms"])==score_ruler.role(b["mechanisms"]) for a,b in pairs),
                new_confirmed=incremental_confirmation(first,second)[0],
                core=sum(core_ledger(a["ledger_after"])==core_ledger(b["ledger_after"]) for a,b in pairs))
