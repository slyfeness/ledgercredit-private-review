"""Validate v13.1 Q0 and reconstruct candidates strictly from prior records."""
from ledger_v131 import UNKNOWN, same
from v13_rules import validate_q0 as inherited_q0


def validate_q0(value):
    errors=inherited_q0(value)
    if not errors and len(value["conditions"])-1 > 10:
        errors.append("c 开头的条件不超过 10 条，请合并同一对象同一件事的细节")
    return errors


def prior_candidates(steps):
    names=[]
    for row in steps:
        chain=row.get("answer_chain") or {}
        candidates=[r["object"] for r in row.get("targets",[])]
        candidates.append(chain.get("answer"))
        candidates.extend(x["object"] for x in chain.get("linked",[]))
        candidates.extend(x["object"] for x in row.get("excluded",[]))
        for name in candidates:
            if not isinstance(name,str) or (name:=name.strip()) in ("",UNKNOWN):
                continue
            if not any(same(name,other) for other in names):
                names.append(name)
                if len(names)==30:
                    return names
    return names
