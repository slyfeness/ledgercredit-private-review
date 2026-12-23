"""V4 ordinary-group and fork amounts, before token placement."""
from collections import defaultdict
import math

def allocate(members,submit="split"):
    if submit not in ("split","full") or len(members)<2:
        raise ValueError("Invalid V4 group")
    size=len(members)
    labels=[x["Y"] for x in members]
    if not all(0<=y<=1 for y in labels):
        raise ValueError("V4 outcome out of range")
    paid=[]
    weights=members[0]["weights"]
    assert all(row["weights"]==weights for row in members)
    assert all(value>0 for value in weights.values()) and math.isclose(math.fsum(weights.values()),1.)
    costs=[sum(a["cost"] for a in x["actions"].values() if "W" in a["tags"]) for x in members]
    complete=all(x["waste_complete"] for x in members)
    group_total=math.fsum(labels)
    for i,row in enumerate(members):
        y=labels[i]
        advantage=y-(group_total-y)/(size-1)
        actions=row["actions"]
        pos=[k for k,a in actions.items() if set(a["tags"]) & {"P-ret","P-use","F+"}]
        neg=[k for k,a in actions.items() if set(a["tags"]) & {"E","F-"}]
        waste=[k for k,a in actions.items() if "W" in a["tags"]]
        amounts={k:dict(result=0.,waste=0.,local=0.) for k in actions}
        if advantage>0:
            for k in pos:
                amounts[k]["result"]=advantage if submit=="full" and "F+" in actions[k]["tags"] else advantage/len(pos)
        elif advantage<0:
            for k in neg:
                amounts[k]["result"]=advantage/len(neg)
        cost=costs[i]
        if complete and cost>0:
            excess=math.fsum(max(0.,cost-costs[j])/cost for j,v in enumerate(labels) if j!=i and v>=y)/(size-1)
            for k in waste:
                amounts[k]["waste"]=-excess*actions[k]["cost"]/cost
        else:
            excess=0.
        relation_awards={}
        if group_total==0:
            for rel,weight in weights.items():
                rel_i=row["relations"][rel]
                others=math.fsum(other["relations"][rel]["interval"][1] for j,other in enumerate(members) if j!=i)/(size-1)
                money=weight*max(0.,rel_i["interval"][0]-others)
                if money:
                    assert rel_i["ret"] is not None and rel_i["use"] is not None
                    assert actions[rel_i["ret"]]["round"]<actions[rel_i["use"]]["round"]
                    amounts[rel_i["ret"]]["local"]+=money/2
                    amounts[rel_i["use"]]["local"]+=money/2
                    relation_awards[rel]=money
        for item in amounts.values():
            item["total"]=math.fsum(item.values())
        paid.append(dict(outcome_advantage=advantage, amounts=amounts, relation_awards=relation_awards,
                         costs=cost,excess=excess,waste_compared=complete,
                         unallocated_outcome=(advantage if (advantage>0 and not pos) or (advantage<0 and not neg) else 0.)))
    return paid

def fork_advantages(y,trusted,lengths,searches,pair,responsible,unnecessary):
    size=len(y)
    assert size>=2 and all(len(v)==size for v in (trusted,lengths,searches,pair,responsible,unnecessary))
    assert all(x in (0,1) for x in y) and all(not x or y[i]==1 for i,x in enumerate(trusted))
    assert all(len(row)==size for matrix in (pair,responsible,unnecessary) for row in matrix)
    score=[[0.]*size for _ in range(size)]
    all_success=all(trusted)
    for i in range(size):
        for j in range(size):
            assert bool(pair[i][j])==bool(pair[j][i])
            if i==j or not pair[i][j]:
                continue
            if trusted[i] and y[j]==0 and responsible[i][j]:
                score[i][j]=1.
            elif all_success and unnecessary[i][j] and lengths[i]<lengths[j] and searches[i]<=searches[j]:
                score[i][j]=1.-lengths[i]/lengths[j]
    return [math.fsum(score[i][j]-score[j][i] for j in range(size))/(size-1) for i in range(size)]

def fork_local(members,shared_done,first_actions):
    """All-wrong branches. Keep only the frozen incomplete relation shares on the first decision."""
    assert all(x["Y"]==0 for x in members) and len(first_actions)==len(members)
    winners=allocate(members)
    result=[]
    for i,(row,winner) in enumerate(zip(members,winners,strict=True)):
        amounts=defaultdict(float)
        for rel,value in winner["relation_awards"].items():
            if rel in shared_done:
                continue
            for action in (row["relations"][rel]["ret"],row["relations"][rel]["use"]):
                if action in first_actions[i]:
                    amounts[action]+=value/2
        result.append(dict(amounts))
    return result
