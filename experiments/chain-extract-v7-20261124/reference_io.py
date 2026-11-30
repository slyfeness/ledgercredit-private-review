"""Print original reference material and write only hand-entered reference decisions."""
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,"code")
from chain_extractor import prepare, jsonl, replace_text
from chain_extractor_v3 import state_line

ROOT = Path.cwd()


def load_records():
    conditions = {str(row["query_id"]):row for line in (ROOT/"CONDITIONS.jsonl").read_bytes().splitlines()
                  if line for row in [json.loads(line)]}
    selection = json.loads((ROOT/"SELECTION.json").read_bytes())
    gate = json.loads((ROOT/"CONDITION_STAGE.json").read_bytes())
    assert sha256((ROOT/"CONDITIONS.jsonl").read_bytes()).hexdigest() == gate["conditions_sha256"]
    assert sha256((ROOT/"SELECTION.json").read_bytes()).hexdigest() == gate["selection_sha256"]
    return conditions, selection


def original(q):
    conditions, selection = load_records()
    assert q in selection["references"]
    source = ROOT/"reference_inputs"
    raw=(source/f"{q}.json").read_bytes()
    terminal=json.loads((source/f"{q}.terminal.json").read_bytes())
    assert sha256(raw).hexdigest() == selection["traces"][q]["trace_sha256"] == terminal["trajectory"]["sha256"]
    trace = json.loads(raw)
    # Fully preserve the recorder's reasoning for the reference reading.
    data = prepare(trace, terminal, {"head":10**8,"tail":10**8})
    return data, conditions[q], selection["traces"][q], trace


def display(q, parts, start, stop):
    data, c, meta, trace = original(q)
    print(data["question"])
    for row in c["conditions"]:
        print(row["id"], "asked" if row.get("asked") else "", row["text"])
    seen = set()
    for ring in data["rings"]:
        kind=ring["type"]
        idx=ring.get("stage", 0 if kind=="start" else meta["steps"]+1)
        show = start <= idx <= stop
        if show:
            print(f"\n### {idx} {kind}")
        if kind=="start" and show:
            print(ring["thinking"])
        if kind=="call":
            for call in ring["calls"]:
                if show:
                    print("QUERY",call["query"],"visible",call["fed_to_model"])
                for doc in call["returned"]:
                    key=(doc["docid"],doc.get("snippet"))
                    already=key in seen
                    if show:
                        content=doc.get("snippet") or doc.get("text") or ""
                        if "returns" in parts and not already:
                            print(doc["docid"], content)
                        elif not already:
                            print(doc["docid"],content.splitlines()[0] if content else "")
                        else:
                            print(doc["docid"], "(同一片段已出现)")
                    seen.add(key)
            if show and "thought" in parts:
                print("AFTER",ring["thinking_after"])
        if kind=="final" and show:
            if not meta["steps"] and "thought" in parts:
                print(ring["thinking"])
            print("FINAL",ring["formal_answer"],ring["termination_reason"])
    if "unfed" in parts:
        # The reference reads the actual unconsumed returns separately.
        for step, ring in enumerate((r for r in data["rings"] if r["type"]=="call"),1):
            if not start<=step<=stop or all(call["fed_to_model"] for call in ring["calls"]):
                continue
            for event in trace["tool_events"]:
                if event["round_id"] == ring["round_id"]:
                    print("RECORDER RETURN", event.get("exact_result"))


def write(q):
    data,c,meta,_ = original(q)
    rows = json.loads((ROOT/"notes"/f"{q}.json").read_bytes())
    assert len(rows)==meta["steps"]+2
    ids=[row["id"] for row in c["conditions"]]
    out=ROOT/"review"/f"REF/{q}__rep1"
    out.mkdir(parents=True,exist_ok=True)
    reference, notes = [], [f"# {q}__rep1 参考链",""]
    old={"candidates":[],"confirmed":[],"open":ids}
    for stage,(main,alternates,excluded,checking,confirmed,note) in enumerate(rows):
        names = ([main] if main else [])+alternates+excluded
        assert len(names)==len(set(names)) and set(confirmed)<=set(ids) and note.strip()
        candidates=[{"name":n,"status":role} for ns,role in (([main] if main else [],"当前"),
                    (alternates,"备选"),(excluded,"已排除")) for n in ns]
        state={"candidates":candidates,"confirmed":[key for key in ids if key in confirmed],
               "open":[key for key in ids if key not in confirmed]}
        kind="start" if stage==0 else ("final" if stage==len(rows)-1 else "call")
        prev_roles={(r["name"].casefold(),r["status"]) for r in old["candidates"]}
        roles={(r["name"].casefold(),r["status"]) for r in candidates}
        changed=roles!=prev_roles or set(state["confirmed"])!=set(old["confirmed"])
        reference.append({"type":kind,"stage":stage,"state":state,"checking_object":checking,
                          "state_carried_due_to_failure":False,"state_changed":changed})
        old=state
        title="起点" if stage==0 else ("终点" if kind=="final" else f"第 {stage} 次调用")
        notes.extend([f"## {title}","",note,"",state_line(state),""])
    jsonl(out/"REF_STATE.jsonl",reference)
    replace_text(out/"REF_CHAIN.md","\n".join(notes))


if __name__=="__main__":
    op,q,*args=sys.argv[1:]
    if op=="show":
        display(q,args[0].split(","),int(args[1]),int(args[2]))
    else:
        write(q)
