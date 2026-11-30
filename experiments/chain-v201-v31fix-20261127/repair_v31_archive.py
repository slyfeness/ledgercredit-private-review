"""Repair only archived V31 query actions, using native tool events by round."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def write(path,value):
    data=(json.dumps(value,ensure_ascii=False,indent=1)+"\n").encode("utf8")
    with path.open("xb") as stream:
        stream.write(data)


def action_value(action):
    args=action["arguments"]
    if "query" in args:
        query=args["query"]
        if not isinstance(query,str) or not query.strip() or query.strip()=="open None":
            raise ValueError("Invalid native search query.")
        return query
    doc=args.get("docid")
    if action["name"]=="open" and isinstance(doc,(str,int)) and str(doc).strip():
        return f"open {doc}"
    raise ValueError(f"Unsupported native action: {action['name']}")


def repair(original, actions):
    source=original["V31"]
    if set(source)!=set(actions):
        raise ValueError("V31 native trajectory roster differs from the archive.")
    revised={}
    for tid,case in source.items():
        by_round=defaultdict(list)
        for action in actions[tid]:
            by_round[action["round_id"]].append(action_value(action))
        if len(by_round)!=len(case["steps"]) or set(by_round)!={s["round_id"] for s in case["steps"]}:
            raise ValueError(f"Tool round coverage differs for {tid}.")
        updated=[]
        for step in case["steps"]:
            old, fresh=step["query"],by_round[step["round_id"]]
            if len(old)!=len(fresh):
                raise ValueError(f"Tool count differs for {tid}/{step['step']}.")
            updated.append(step|{"query":fresh})
        revised[tid]=case|{"steps":updated}
    return original|{"V31":revised}


def archive_metrics(original,fixed,actions):
    unaffected=[g for g in original if g!="V31"]
    assert set(unaffected)=={"BCP10","SAGE7","DSW7"}
    assert set(original)==set(fixed) and all(original[g]==fixed[g] for g in unaffected)
    masked={}
    restored=0
    for tid,tr in fixed["V31"].items():
        a=original["V31"][tid]["steps"]
        assert len(a)==len(tr["steps"])
        masked[tid]=tr|{"steps":[new|{"query":old["query"]} for old,new in zip(a,tr["steps"],strict=True)]}
        restored+=sum(before=="open None" and after!="open None" and bool(after.strip())
                      for old,new in zip(a,tr["steps"],strict=True)
                      for before,after in zip(old["query"],new["query"],strict=True))
    assert masked==original["V31"]
    def open_none(groups):
        return {g:sum(q=="open None" for t in traces.values() for s in t["steps"] for q in s["query"])
                for g,traces in groups.items()}
    by_tool=Counter(a["name"] for actions in actions.values() for a in actions if "query" in a["arguments"])
    n_steps=sum(len(c["steps"]) for c in fixed["V31"].values())
    before,after=open_none(original),open_none(fixed)
    assert len(fixed["V31"])==26 and n_steps==324
    assert by_tool["search-server-search"]==restored==326
    assert before=={"BCP10":0,"SAGE7":0,"DSW7":0,"V31":326} and not any(after.values())
    return dict(v31_trajectories=26,v31_steps=n_steps,
                unchanged_groups={g:True for g in unaffected},
                v31_equal_except_query=True,
                native_search_actions=by_tool,restored_nonempty_searches=restored,
                archived_open_none_before=before,archived_open_none=after)


def main(args):
    old_bytes=args.source.read_bytes()
    old=json.loads(old_bytes)
    natives=read(args.actions)
    source_sha=sha256(old_bytes).hexdigest()
    if source_sha!=natives["source_archive_sha256"]:
        raise ValueError("The frozen input differs from the native export manifest.")
    fixed=repair(old,natives["actions"])
    metrics=archive_metrics(old,fixed,natives["actions"])
    write(args.output,fixed)
    metrics|=dict(original_input_sha256=source_sha,fixed_input_sha256=sha256(args.output.read_bytes()).hexdigest(),
                  native_actions_sha256=sha256(args.actions.read_bytes()).hexdigest())
    assert read(args.output)==fixed
    write(args.audit,metrics)
    print(json.dumps(metrics,ensure_ascii=False),flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for arg in ("source","actions","output","audit"):
        p.add_argument("--"+arg,type=Path,required=True)
    main(p.parse_args())
