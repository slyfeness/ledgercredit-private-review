"""Prepare source-frozen v7 records using only eligible training trajectories."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from time import monotonic

from chain_extractor import encode, jsonl, load, prepare, replace_text
from chain_extractor_v2 import prompt_hashes
from chain_extractor_v7 import extract_conditions, read_prompts

SEED = 20261124
EXISTING = {"C": ("170", "528"), "W": ("301", "853"), "N": ("55", "429", "1055", "183")}
NEW_COUNTS = {"C": 10, "W": 6, "N": 16}
SPLIT = "f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"


def digest(raw):
    return sha256(raw).hexdigest()


def select(source, index_path, split_path):
    raw = split_path.read_bytes()
    split = json.loads(raw)
    train, test = (set(map(str, split[k])) for k in ("train", "test"))
    assert digest(raw) == SPLIT and len(train) == 664 and len(test) == 166 and not train & test
    manifest = load(index_path)
    # The review index supplies frozen outcome metadata. Trajectory files are opened after membership checks.
    if isinstance(manifest, dict):
        if "rows" in manifest:
            manifest = manifest["rows"]
        elif "trajectories" in manifest:
            manifest = manifest["trajectories"]
        elif "cases" in manifest:
            manifest = manifest["cases"]
        else:
            manifest = list(manifest.values())
    rows = {str(row["id"]).removesuffix("__rep1"): row for row in manifest}
    assert len(rows) == 100 and Counter(r["outcome"] for r in rows.values()) == {"C": 27, "W": 12, "N": 61}
    assert set(rows) == {p.name.removesuffix("__rep1") for p in (source/"trajectories").glob("*__rep1")}
    skipped = Counter()
    rng = Random(SEED)
    order = {}
    withheld = {}
    for group, initial in EXISTING.items():
        assert all(q in train and rows[q]["outcome"] == group for q in initial)
        candidates = sorted((q for q, row in rows.items() if row["outcome"] == group and q not in initial), key=int)
        rng.shuffle(candidates)
        withheld[group] = [q for q in candidates if q in test]
        order[group] = [q for q in candidates if q in train]

    features = {}
    def inspect(q):
        if q not in features:
            assert q in train
            tracefile = source / "trajectories" / (q + "__rep1") / "trajectory.json"
            value = load(tracefile)
            calls = Counter(e["round_id"] for e in value["tool_events"])
            features[q] = (not calls, any(count > 1 for count in calls.values()))
        return features[q]

    fresh = {group: order[group][:NEW_COUNTS[group]] for group in NEW_COUNTS}
    required = set()
    for index, minimum in ((0, 2), (1, 3)):
        matches = [q for q in order["N"] if inspect(q)[index]]
        assert len(matches) >= minimum
        required.update(matches[:minimum])
    eligible = [q for q in order["N"] if q not in required]
    chosen = required | set(eligible[:NEW_COUNTS["N"]-len(required)])
    fresh["N"] = [q for q in order["N"] if q in chosen]
    references = Random(SEED).sample([q for group in ("C", "W", "N") for q in fresh[group]], 10)
    selected = {group:list(EXISTING[group])+fresh[group] for group in EXISTING}
    return rows, selected, fresh, references, withheld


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


def prepare_inputs(source, index, split, out, cfg):
    rows, groups, fresh, refs, withheld = select(source, index, split)
    prepared = out / "prepared"
    prepared.mkdir()
    audits = {}
    for group, qids in groups.items():
        for q in qids:
            tid = q + "__rep1"
            folder = source/"trajectories"/tid
            raw = (folder/"trajectory.json").read_bytes()
            terminal = load(folder/"TERMINAL.json")
            trace_sha = digest(raw)
            assert terminal["run_id"] == tid and str(terminal["query_id"]) == q
            assert trace_sha == terminal["trajectory"]["sha256"] == rows[q]["source_sha256"]
            trace = json.loads(raw)
            data = prepare(trace, terminal, cfg["thought_truncation"])
            assert digest(data["question"].encode("utf-8")) == terminal["question_sha256"]
            rings = [r for r in data["rings"] if r["type"] == "call"]
            facts = {"group":group, "trajectory_id":tid, "trace_sha256":trace_sha, "terminal":terminal["status"],
                     "strict":strict_steps(trace,rings), "steps":len(rings),
                     "parallel":any(len(r["calls"])>1 for r in rings)}
            replace_text(prepared/f"{q}.json", encode(data)+"\n")
            facts["prepared_sha256"] = digest((prepared/f"{q}.json").read_bytes())
            audits[q] = facts
    assert len(audits) == 40 and len(refs) == 10
    assert sum(not audits[q]["steps"] for q in fresh["N"]) >= 2
    assert sum(audits[q]["parallel"] for q in fresh["N"]) >= 3
    selection = {"seed":SEED,"split_sha256":SPLIT,"groups":groups,"new":fresh,"references":refs,"traces":audits}
    replace_text(out/"SELECTION.json",encode(selection)+"\n")
    lines = ["# v7 抽样", "", f"随机种子 {SEED}。依据冻结的 100 条轨迹结果索引，按组洗牌并跳过测试 ID。", "",
             "|组|沿用|新增|跳过的测试 ID 数|","|---|---|---|---:|"]
    for group in groups:
        lines.append(f"|{group}|{'、'.join(EXISTING[group])}|{'、'.join(fresh[group])}|{len(withheld[group])}|")
    lines.extend(["", "新抽未交卷组在随机顺序中优先保留满足零调用和并行配额的轨迹，再按同组随机顺序补满。",
                  f"其中零调用 {sum(not audits[q]['steps'] for q in fresh['N'])} 条，并行 {sum(audits[q]['parallel'] for q in fresh['N'])} 条。",
                  "", "## 参考集", "", "、".join(q + "（" + audits[q]["group"] + "）" for q in refs), ""])
    replace_text(out/"SAMPLE.md","\n".join(lines))
    print(encode({"groups":groups,"references":refs,
                  "steps":sum(v["steps"] for v in audits.values()), "skipped_test_counts":{g:len(v) for g,v in withheld.items()}}),flush=True)
    return selection


def configuration(service_path):
    root = Path(__file__).parent
    service = load(service_path)
    assert (service["job"], service["tp"], service["replicas"], service["eager"], service["prefix_cache"]) == ("198387",1,4,False,True)
    import os
    from urllib.parse import urlsplit
    import http.client
    assert os.environ["SLURM_JOB_ID"] == service["job"]
    for url in service["endpoints"]:
        dest = urlsplit(url)
        assert dest.scheme == "http" and dest.hostname == "127.0.0.1" and dest.path == "/v1"
        conn = http.client.HTTPConnection(dest.hostname,dest.port,timeout=10)
        try:
            conn.request("GET","/v1/models")
            response=conn.getresponse()
            assert response.status==200 and any(row["id"]=="gpt-oss-120b" for row in json.loads(response.read())["data"])
        finally:
            conn.close()
    prompts = read_prompts(root)
    assert prompt_hashes(prompts) == load(root/"PROMPT_HASHES_V7.json")
    config = load(root/"config_v7.json")
    assert (config["reasoning_effort"],config["temperature"],config["max_tokens"]) == ("medium",0,16384)
    return service, config, prompts


def main(source, index, split, out, service_path):
    t = monotonic()
    service, cfg, prompts = configuration(service_path)
    selected = prepare_inputs(source,index,split,out,cfg)
    preparation = monotonic()-t
    started = monotonic()
    urls = service["endpoints"]
    qids = [q for ids in selected["groups"].values() for q in ids]
    def one(pair):
        i,q = pair
        data = load(out/"prepared"/f"{q}.json")
        result = extract_conditions(data["question"], prompts["C"], {**cfg, "url":urls[i%4]}, out/"condition_cache"/q)
        print(encode({"condition_completed":q, "attempts":len(result["attempts"]), "fallback":result["sentence_fallback"]}),flush=True)
        return {"query_id":q, **result}
    with ThreadPoolExecutor(max_workers=40) as executor:
        result = list(executor.map(one,enumerate(qids)))
    jsonl(out/"CONDITIONS.jsonl",result)
    gate = {"selection_sha256":digest((out/"SELECTION.json").read_bytes()),
            "conditions_sha256":digest((out/"CONDITIONS.jsonl").read_bytes()),
            "prepare_seconds":preparation, "conditions_seconds":monotonic()-started}
    replace_text(out/"CONDITION_STAGE.json",encode(gate)+"\n")
    print(encode({"conditions_complete":len(result),"requests":sum(len(r["attempts"]) for r in result),**gate}),flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
