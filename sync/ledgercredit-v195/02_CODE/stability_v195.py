"""Historical fact and reaction alignment metrics."""
from collections import Counter
from ledger_v195 import key, norm, words

def fact_key(f):
    return (f["doc"],key(f["object"]),norm(f["quote"]),tuple(sorted((x["id"],x["effect"]) for x in f["conditions"])))


def document_outcome(row):
    return {(i,c["doc"]):frozenset(fact_key(f) for f in c["facts"]) for i,c in enumerate(row["calls"]["D"])}


def q_outcome(row):
    observed = row["verified_q"]["reactions"]
    return {fact_key(f):observed.get(f["eid"], {}).get("reaction") for f in row["evidence"]}


def v_outcome(row):
    return {key(c["object"]): c["verdict"] for c in row["calls"]["V"]}


def t_shape(row, *, legacy=True):
    t = row["intent"]
    return (t["action"],tuple(sorted((key(x["object"]),tuple(sorted(x["conditions"]))) for x in t["targets"])),
            t["repeat_of"],tuple(sorted(key(p) for p in t.get("premises", []))) if legacy else ())


def condition_shape(f):
    return tuple(sorted((c["id"], c["effect"]) for c in f["conditions"]))


def semantic_documents(row):
    return {(i, c["doc"]): list({fact_key(f): f for f in c["facts"]}.values())
            for i, c in enumerate(row["calls"]["D"])}


def match_facts(left, right, eligible, rank):
    """Maximum one-to-one alignment, with deterministic input-based tie-breaking."""
    choices = [sorted((j for j, b in enumerate(right) if eligible(a, b)),
                      key=lambda j: (rank(a, right[j]), j)) for a in left]
    matches = {}

    def place(i, seen):
        for j in choices[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matches or place(matches[j], seen):
                matches[j] = i
                return True
        return False

    for i in sorted(range(len(left)), key=lambda i: (len(choices[i]), i)):
        place(i, set())
    return [(left[i], right[j]) for j, i in sorted(matches.items())]


def historical_same(a,b):
    x,y=words(a),words(b)
    return bool(x and y) and (x==y or (len(x)>=2 and len(y)>=2 and x[0]==y[0] and x[-1]==y[-1]))


def align_reactions(a, b, comparator=historical_same):
    left, right = a["evidence"], b["evidence"]
    # Keep exact, then condition-equal links before matching remaining same-document entities.
    matched = []
    for rule in (
        lambda x, y: fact_key(x) == fact_key(y),
        lambda x, y: condition_shape(x) == condition_shape(y),
        lambda x, y: True,
    ):
        part = match_facts(left, right,
                           lambda x,y: x["doc"] == y["doc"] and comparator(x["object"],y["object"]) and rule(x,y),
                           lambda x,y: -len(set(condition_shape(x)) & set(condition_shape(y))))
        l_used = {x["eid"] for x, _ in part}
        r_used = {y["eid"] for _, y in part}
        left = [x for x in left if x["eid"] not in l_used]
        right = [y for y in right if y["eid"] not in r_used]
        matched.extend(part)
    return matched


def core_ledger(state):
    return (
        key(state["bet"]),
        frozenset((key(row["object"]), row["condition"]) for row in state["confirmed"]),
        frozenset(key(obj) for obj in state["rejected"]),
        frozenset((key(row["object"]), row["condition"]) for row in state["conflicts"]),
    )


def local_events(row):
    def signature(event):
        conditions = event.get("conditions", [])
        links = tuple(sorted(
            (c["id"], c["effect"]) if isinstance(c, dict) else (c, "") for c in conditions
        ))
        return (event["type"], key(event["object"]), event.get("condition"), links,
                key(event.get("previous")), event.get("verdict"), event.get("in_question"))
    return (frozenset(signature(e) for e in row["state_changes"]),
            (row["parsed"].get("next_move") or {}).get("type"))


def agreement(rows, comparator=historical_same):
    out = Counter()
    for a,b in rows:
        out.update(stages=1, repeat=int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"]),
                   t=int(t_shape(a)==t_shape(b)),
                   t_core=int(t_shape(a,legacy=False)==t_shape(b,legacy=False)),
                   step_local_events=int(local_events(a)==local_events(b)),
                   ledger_exact=int(a["ledger_after"]==b["ledger_after"]),
                   ledger_core=int(core_ledger(a["ledger_after"])==core_ledger(b["ledger_after"])),
                   q_bet=int((a["parsed"]["bet"] is None and b["parsed"]["bet"] is None)
                             or comparator(a["parsed"]["bet"],b["parsed"]["bet"])))
        maxa,maxb = (r["parsed"].get("next_move") for r in (a,b))
        if maxa and maxb:
            out["next_common"] += 1
            out["next_same_type"] += maxa["type"] == maxb["type"]
            out["next_same_locator"] += (maxa["type"],maxa["said_in"]) == (maxb["type"],maxb["said_in"])
        if maxa or maxb:
            out["next_union"] += 1
        if a["parsed"]["repeat_of"] is not None or b["parsed"]["repeat_of"] is not None:
            out["repeat_positive_total"] += 1
            out["repeat_positive"] += int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"])
        m1,m2 = document_outcome(a),document_outcome(b)
        for i in m1.keys() | m2.keys():
            if m1.get(i) or m2.get(i):
                out["d_total"] += 1
                out["d"] += m1.get(i)==m2.get(i)
        da,db = semantic_documents(a),semantic_documents(b)
        for i in da.keys() | db.keys():
            left,right = da.get(i, []), db.get(i, [])
            if left or right:
                out["d_semantic_total"] += 1
                paired = match_facts(left,right,lambda x,y: comparator(x["object"],y["object"]) and
                                     condition_shape(x)==condition_shape(y),lambda x,y:0)
                out["d_semantic"] += len(paired) == len(left) == len(right)
                out["d_fact_matched"] += len(paired)
                out["d_fact_union"] += len(left) + len(right) - len(paired)
        paired = align_reactions(a,b,comparator)
        out["q_semantic_common"] += len(paired)
        out["q_semantic_union"] += len(a["evidence"]) + len(b["evidence"]) - len(paired)
        for x,y in paired:
            x_label = a["verified_q"]["reactions"].get(x["eid"], {}).get("reaction")
            y_label = b["verified_q"]["reactions"].get(y["eid"], {}).get("reaction")
            if x_label is not None and y_label is not None:
                out["q_semantic_total"] += 1
                out["q_semantic"] += x_label == y_label
        q1,q2 = q_outcome(a),q_outcome(b)
        v1,v2 = v_outcome(a),v_outcome(b)
        for tag,left,right in (("q",q1,q2),("v",v1,v2)):
            out[f"{tag}_union"] += len(left.keys() | right.keys())
            out[f"{tag}_common"] += len(left.keys() & right.keys())
            for j in left.keys() & right.keys():
                if left[j] is not None and right[j] is not None:
                    out[f"{tag}_total"] += 1
                    out[tag] += left[j]==right[j]
    return out


