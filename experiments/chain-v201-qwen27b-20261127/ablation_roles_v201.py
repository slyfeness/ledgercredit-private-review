"""Offline comparison adapter for the frozen credit role classifier."""
from collections import Counter
from ledger_v201 import same, searches_for


def chain_credit_inputs(rows):
    records, derived = [], []
    restrictions = set()
    for i,row in enumerate(rows):
        before = rows[i-1]["ledger_after"] if i else {"conflicts":[],"rejected":[]}
        t,q=row["intent"],row["verified_q"]
        position={c["id"] for c in row["got"] for c in c["conditions"] if c["effect"]=="支持"}
        evidence=[]
        for f in row["got"]:
            links=[dict(id=c["id"],effect="冲突" if c["effect"]=="否定" else "支持")
                   for c in f["conditions"] if c["effect"] in ("支持","否定")]
            if links:
                evidence.append(dict(key=f["id"],about=f["object"],conditions=links,strength="直接"))
        reactions={f["id"]:q["reactions"][f["eid"]]["reaction"] for f in row["evidence"]
                   if f["eid"] in q["reactions"] and not f["old"]}
        late=[f["id"] for f in row["evidence"] if f["old"]
              and q["reactions"].get(f["eid"],{}).get("reaction")=="采纳"]
        events=row["state_changes"]
        excluded=[{"object":e["object"],"valid":e.get("verdict"),"basis":
                   {True:"条件",False:"题外"}.get(e.get("in_question"),"不明"),
                   "reason":e.get("reason")} for e in events if e["type"]=="否定"]
        labels=set()
        improved=bool(position) or any(e["type"] in ("确认","回头采纳","新证据重开已排除") for e in events)
        if t["queries"] and t["recheck_confirmed"] and not improved:
            labels.add("重复核实")
        if t["queries"] and t["repeat_of"] is not None and not improved:
            labels.add("原地打转")
        if any(e.get("code")=="revisit_rejected_no_new_evidence" and searches_for(t,e["object"])
               and any(same(e["object"],old) for old in before["rejected"])
               for e in events):
            labels.add("追已排除")
        if any(searches_for(t,e["object"]) for e in before["conflicts"]):
            labels.add("知错不改")
        added={item["term"].casefold().strip() for item in t["self_constraints"]}
        if added & restrictions and not improved:
            labels.add("沿限定走")
        restrictions=added
        records.append(dict(query=t["queries"],targets=t["targets"],earlier_adopted=late,
                            verdicts=reactions,evidence=evidence))
        derived.append(dict(labels=sorted(labels),excluded_now=excluded,
                            chain={"answer":row["ledger_after"]["bet"]},
                            missed=[f["id"] for f in row["unheeded"]]))
    return records,derived


def classify(rows, conditions, credit, correct, g_positive):
    records, base = chain_credit_inputs(rows)
    assert all(r["step"]==i for i,r in enumerate(rows,1))
    has_final=any(r["parsed"]["next_move"]["type"]=="submit_answer" for r in rows)
    params=credit.PARAMS | {"privileged":False,"gate_two_pass":False}
    inputs=dict(outcome={"submitted":has_final},has_final=has_final,params=params)
    units, positive, negative_a, _=credit.extract_events(records,base,conditions,**inputs)
    filtered=[d|{"missed":[k for k in d["missed"] if (i,k) in g_positive]}
              for i,d in enumerate(base,1)]
    _, _, eligible, _=credit.extract_events(records,filtered,conditions,**inputs)
    # Preserve every A contribution and every non-O1 charge, including P2.
    # The filtered run only identifies omission events whose source fact passed G.
    negative_b={}
    for u in units:
        allowed=Counter((m,t) for m,t in eligible[u] if t.startswith("没用"))
        keep=[]
        for event in negative_a[u]:
            if not event[1].startswith("没用"):
                keep.append(event)
            elif allowed[event]:
                keep.append(event)
                allowed[event]-=1
        assert not sum(allowed.values()),u
        negative_b[u]=keep
    data=[]
    for negative in (negative_a,negative_b):
        roles,_=credit.assign_roles(units,positive,negative,correct,params=params)
        data.append({u:dict(role=roles[u],negative=[tag for _,tag in negative[u]],
                            positive=[tag for _,tag in positive[u]]) for u in units if isinstance(u,int)})
    return data
