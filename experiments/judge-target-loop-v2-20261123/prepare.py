"""Freeze the selected source records and prepare private annotation inputs."""
from argparse import ArgumentParser
from collections import defaultdict
import hashlib
import json
import re
from pathlib import Path

from common import result_snippets, require

CHOICES = ("170", "377", "270")
OTHERS = ("528", "970", "20")
SPLIT_SHA = "f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
GOLD_SHA = "c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False)
        stream.write("\n")


def submitted_answer(terminal, rounds):
    if terminal["status"] != "MODEL_FINAL_STOP":
        return None
    text = (rounds[-1].get("content") or "").strip()
    require(bool(text), "missing_submitted_final")
    text = re.sub(r"^\s*(?:\*\*)?(?:final\s+answer|exact\s+answer|answer)\s*:(?:\*\*)?\s*",
                  "", text, count=1, flags=re.IGNORECASE)
    return text.strip().removeprefix("**").removesuffix("**").strip()


def inputs(source, gold, split, manifest):
    from ledger_grpo.ledgercredit.ledger import repeat_flags
    from ledger_grpo.ledgercredit.stages import search_records, tool_event

    raw_split, raw_gold = split.read_bytes(), gold.read_bytes()
    require(digest(raw_split) == SPLIT_SHA and digest(raw_gold) == GOLD_SHA, "frozen_gold_or_split_sha")
    splits = json.loads(raw_split)
    train, test = (set(map(str, splits[k])) for k in ("train","test"))
    require(len(test)==166 and not train & test, "frozen_partition")
    first=next(qid for qid in CHOICES if qid in train and qid not in test)
    ids=[first,*OTHERS]
    require(all(qid in train and qid not in test for qid in ids), "nontraining_id")
    # Match selected answer keys in the serialized mapping, and decode selected values only.
    answer_map=raw_gold.split(b'"provenance"',1)[0]
    string=rb'"(?:[^"\\]|\\.)*"'
    provenance = read(manifest)
    cases = []
    for qid in ids:
        tid=qid+"__rep1"
        partition="train"
        key=rb'(?<!\\)"'+qid.encode()+rb'"\s*:\s*'
        value=string+rb'|\[\s*(?:'+string+rb'\s*,\s*)*'+string+rb'\s*\]'
        matches=re.findall(key+b'('+value+b')',answer_map)
        require(len(matches)==1, "selected_gold_not_unique")
        gold=json.loads(matches[0])
        gold=[gold] if isinstance(gold,str) else gold
        require(gold and all(isinstance(x,str) for x in gold), "selected_gold_schema")
        root = source / "trajectories" / tid
        terminal = read(root / "TERMINAL.json")
        raw = (root / "trajectory.json").read_bytes()
        require(terminal["run_id"] == tid and str(terminal["query_id"]) == qid
                and digest(raw) == terminal["trajectory"]["sha256"] == provenance[tid],
                "natural_cohort_sha")
        trace = json.loads(raw)
        rounds = trace["rounds"]
        received = [r for r in rounds if r.get("response_received") is True]
        require(received and len(rounds) == terminal["actor_calls"], "round_inventory")
        history = received[0]["actor_visible_messages"]
        texts = [m["content"] for m in history if m["role"] == "user"]
        require(len(texts) == 1 and isinstance(texts[0], str) and texts[0].strip(), "question_metadata")
        require(digest(texts[0].encode()) == terminal["question_sha256"], "question_sha")
        by_round = {r["round_id"]:r for r in received}
        order = [r["round_id"] for r in received]
        require(sorted(set(order)) == order, "round_order")
        following = dict(zip(order, received[1:]))
        prepared = [dict(round_id=r["round_id"], thought=r.get("reasoning_content") or "",
                         assistant_text=r.get("content") or "") for r in received]
        events = trace["tool_events"]
        require(len(events) == terminal["tool_calls"] and len({e["event_id"] for e in events}) == len(events),
                "tool_inventory")
        require([e["round_id"] for e in events] == sorted(e["round_id"] for e in events), "tool_order")
        earlier, seen, calls, strict = [], set(), [], []
        for idx, event in enumerate(events, 1):
            rid = event["round_id"]
            require(rid in by_round and event["tool_name"] == "search-server-search", "unexpected_tool")
            require(event.get("return_utc") is not None and isinstance(event.get("exact_result"), str), "missing_return")
            args = event["exact_arguments"]
            if isinstance(args, str):
                args = json.loads(args)
            require(isinstance(args.get("query"),str), "query_type")
            nxt = following.get(rid)
            possible = nxt and nxt.get("actor_visible_messages")
            fed = bool(possible and nxt["token_accounting"]["exact_prompt_token_ids_equal"] and any(
                m.get("role") == "tool" and m.get("tool_call_id") == event["tool_call_id"]
                and m.get("content") == event["exact_result"] for m in possible))
            ev = tool_event(event, 0, fed)
            snippets = []
            if ev["status"] == "ok":
                results = search_records(json.loads(ev["return_text"]))
                snippets = result_snippets(results)
                if any(not row["title"] and not row["snippet"] for row in snippets):
                    raise ValueError("missing_search_snippets")
            if fed and ev["status"] == "ok":
                _, is_strict = repeat_flags(ev, earlier, seen)
                if is_strict:
                    strict.append(idx)
                earlier.append(ev)
                seen.update(row["docid"] for row in ev["returned_docids"])
            calls.append({"call_idx":idx, "round_id":rid, "event_id":event["event_id"], "query":args["query"],
                          "fed_to_model":fed,"return_status":ev["status"], "results":snippets,
                          "pre_thought":(by_round[rid].get("reasoning_content") or "")[-1500:],
                          "post_thought":((nxt.get("reasoning_content") or "")[:800] if fed else ""),
                          "next_round_id":nxt["round_id"] if fed else None})
        final = submitted_answer(terminal, received)
        # Anchor the submitted entity in the actual Final, using Gold only as a local locator.
        # Pass only the substring from Final to the entity Judge.
        match=[]
        if final:
            for answer in gold:
                match.extend(m[0] for m in re.finditer(r"(?<!\w)"+re.escape(answer)+r"(?!\w)",final,re.IGNORECASE))
        normalized=set(x.casefold() for x in match)
        anchor=max(match,key=len) if len(normalized)==1 else final
        cases.append({"trajectory_id":tid, "question_id":qid, "partition":partition, "question":texts[0],
                      "submitted_answer":anchor, "gold_anchored":len(normalized)==1, "rounds":prepared, "calls":calls, "strict_repeat_I_N":strict,
                      "trajectory_sha256":provenance[tid]})
    return cases


def main():
    parser = ArgumentParser()
    for arg in ("source","gold","split","manifest","out"):
        parser.add_argument("--"+arg,type=Path,required=True)
    a = parser.parse_args()
    cases = inputs(a.source,a.gold,a.split,a.manifest)
    write(a.out, cases)
    print(json.dumps([{"trajectory_id":r["trajectory_id"],"partition":r["partition"],"rounds":len(r["rounds"]),
                       "calls":len(r["calls"]),"title_count":sum(bool(h["title"]) for c in r["calls"] for h in c["results"]),
                       "snippets":sum(len(c["results"]) for c in r["calls"]),
                       "fed":sum(c["fed_to_model"] for c in r["calls"]),"gold_anchored":r["gold_anchored"]} for r in cases]), flush=True)


if __name__ == "__main__":
    main()

