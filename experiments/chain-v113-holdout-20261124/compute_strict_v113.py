from pathlib import Path
from collections import defaultdict
import sys, json
from hashlib import sha256

def strict_steps(trace, rings):
    from ledger_grpo.ledgercredit.ledger import repeat_flags
    from ledger_grpo.ledgercredit.stages import tool_event

    rounds = sorted((r for r in trace["rounds"] if r.get("response_received") is True), key=lambda r:r["round_id"])
    subsequent = {r["round_id"]: next_r for r, next_r in zip(rounds, rounds[1:])}
    groups = defaultdict(list)
    for event in trace["tool_events"]:
        groups[event["round_id"]].append(event)
    assert len(groups) == len(rings)
    earlier, seen, selected = [], set(), {}
    for step, (rid, events) in enumerate(sorted(groups.items()), 1):
        next_round = subsequent.get(rid, {})
        matches = []
        for event in sorted(events, key=lambda e:e["dispatch_order"]):
            fed = bool(next_round.get("token_accounting", {}).get("exact_prompt_token_ids_equal") and any(
                m.get("role") == "tool" and m.get("tool_call_id") == event["tool_call_id"]
                and m.get("content") == event["exact_result"] for m in next_round.get("actor_visible_messages", [])))
            item = tool_event(event, 0, fed)
            if fed and item["status"] == "ok":
                _, strict = repeat_flags(item, earlier, seen)
                if strict:
                    matches.append(event["event_id"])
                earlier.append(item)
                seen.update(row["docid"] for row in item["returned_docids"])
        selected[str(step)] = matches
    return selected

cases = ("270","299","319","301","405","183","233","342")
work = Path(sys.argv[1])
split=json.loads((work/"split.json").read_bytes())
assert sha256((work/"split.json").read_bytes()).hexdigest()=="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
assert set(cases) <= set(map(str,split["train"])) and not set(cases)&set(map(str,split["test"]))
source = Path("/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO4_REGEN_20261122/natural_search/BrowseCompPlus/trajectories")
frozen = json.loads((Path(__file__).parent/"v7_selection_holdout.json").read_bytes())
assert set(frozen)==set(cases)
result={}
for q in cases:
    path=source/(q+"__rep1")/"trajectory.json"
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==frozen[q]["trace_sha256"]
    strict=strict_steps(json.loads(raw),range(frozen[q]["steps"]))
    assert strict==frozen[q]["strict"]
    result[q]=strict
(work/"STRICT.json").write_text(json.dumps(result,separators=(",",":"))+"\n",encoding="utf-8")
print("Verified",sum(len(r) for r in result.values()),"stages and",sum(bool(x) for r in result.values() for x in r.values()),"strict stages")
