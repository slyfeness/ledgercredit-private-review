"""Verify the published archival bytes, aligned costs, and report links."""
import csv
import gzip
import hashlib
import json
import re
import statistics
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
METRICS = ("generation", "prompt", "actor", "tools")
KEYS = ("dataset", "trajectory_id", "stage_id")

def records(name):
    return [json.loads(line) for line in (ROOT / name).read_text(encoding="utf-8-sig").splitlines()]

def key(row):
    return tuple(row[field] for field in KEYS)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def ptr(doc, name):
    for path in name.split("/")[1:]:
        part = path.replace("~1", "/").replace("~0", "~")
        doc = doc[int(part) if isinstance(doc, list) else part]
    return doc

def usage(rounds, events, original):
    assert all(r.get("request_sent", True) and r.get("response_received", True) for r in rounds)
    def total(field):
        return sum((r if original else r["usage"])[field] for r in rounds)
    calls = Counter(
        e["tool_name"] if original else e["call"]["name"]
        for e in events if original or e["dispatched"]
    )
    return {"generation": total("completion_tokens"), "prompt": total("prompt_tokens"),
            "actor": len(rounds), "tools": sum(calls.values()), "by_tool": dict(calls)}

def load_raw(row):
    path = ROOT / row["file"]
    packed = path.read_bytes()
    raw = gzip.decompress(packed)
    assert (sha(packed), len(packed)) == (row["archive_sha256"], row["archive_bytes"]), path
    assert (sha(raw), len(raw)) == (row["raw_sha256"], row["raw_bytes"]), path
    scan(raw, path)
    return json.loads(raw)

SECRETS = {
    "private key": rb"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----",
    "GitHub token": rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{60,})",
    "model API key": rb"(?:sk-proj-[A-Za-z0-9_-]{35,}|sk-ant-[A-Za-z0-9_-]{35,}|sk-[A-Za-z0-9]{40,})",
    "AWS key": rb"AKIA[A-Z0-9]{16}",
    "literal credential header": rb"(?i)(?:authorization.{0,12}bearer) [A-Za-z0-9._-]{25,}",
}

def scan(data, path):
    for label, pattern in SECRETS.items():
        if re.search(pattern, data):
            raise ValueError(f"{label} signature in {path.relative_to(ROOT)}")

def main():
    scope = {key(r): r for r in records("SCOPE_AND_BOUNDARIES.jsonl")}
    manifest_rows = records("RAW_EVIDENCE_MANIFEST.jsonl")
    raw = {(*key(r), r["branch"]): r for r in manifest_rows}
    ledger = {key(r): r for r in records("CASE_ACCOUNTING_20.jsonl")}
    assert len(scope) == len(ledger) == 20 and set(scope) == set(ledger)
    assert Counter(k[0] for k in scope) == {
        "BrowseCompPlus": 5, "DeepSearchWorld": 5, "SAGE": 5, "SciCode": 5}
    assert len(manifest_rows) == len(raw) == 100
    assert set(raw) == {(*k, r) for k in scope for r in ("original", "R1", "R2", "R3", "R4")}
    with (ROOT / "ALIGNED_COST_20_X4.csv").open(encoding="utf-8-sig", newline="") as csv_file:
        csv_rows = list(csv.DictReader(csv_file))
    summaries = {(*key(r), int(r["replicate"])): r for r in csv_rows}
    assert len(csv_rows) == len(summaries) == 80
    results, linked, states = {}, set(), Counter()
    for locator, row in scope.items():
        entry = raw[(*locator, "original")]
        doc = load_raw(entry)
        assert entry["raw_sha256"] == row["original_sha256"]
        assert doc["metadata"]["model"] == "Qwen/Qwen3.5-9B"
        case = (ROOT / entry["file"]).parent
        mbytes = (case / "stage-source-map.json").read_bytes()
        assert sha(mbytes) == row["mapping_sha256"]
        mapping = json.loads(mbytes)
        stage = next(r for r in mapping["stages"] if r["stage_id"] == locator[2])
        assert stage["cut_char"] == row["cut_char"] == 0
        assert stage["batch_calls"] == 1
        ri, ei = stage["row_index"], stage["event_index"]
        events, rounds = doc["tool_events"], doc["rounds"]
        assert rounds[ri]["round_id"] == row["round"] == events[ei]["round_id"]
        assert events[ei]["tool_call_id"] == row["call_id"]
        thought = ptr(doc, row["thought_pointer"])
        assert len(thought) == row["thought_range"][1]
        assert sha(json.dumps(thought, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()) == stage["thought_sha256"]
        assert ptr(doc, row["action_pointer"]) is not None
        assert ptr(doc, row["observation_pointer"]) is not None
        u = usage(rounds[ri:ri+1], events[ei:ei+1], original=True)
        z = usage(rounds[ri+1:], events[ei+1:], original=True)
        books = ledger[locator]
        assert (u, z) == (books["U"], books["Z"])
        assert len(books["runs"]) == 4
        by_tool = Counter(u["by_tool"]) + Counter(z["by_tool"])
        medians = {m: [] for m in METRICS}
        for i, b in enumerate(books["runs"], start=1):
            assert b["replicate"] == i
            d = load_raw(raw[(*locator, f"R{i}")])
            assert (d["dataset"], d["trajectory_id"], d["stage_id"], d["replicate"]) == (*locator, i)
            assert d["stop"] == b["stop"]
            assert d["oracle_anchored"] is True
            assert (d["guide"], d["guide_ids"]) == (row["guide"], row["guide_ids"])
            assert len(d["guide_ids"]) == 2
            if "seeds" in stage:
                assert d["seed"] == stage["seeds"][i-1]
            if b["score"] != "N":
                assert d["final"]
            states[b["score"]] += 1
            rr = usage(d["rounds"], d["tool_events"], original=False)
            assert rr == b["after"]
            assert (set(by_tool) | set(rr["by_tool"])) == set(b["save_by_tool"])
            assert all(delta == by_tool.get(t, 0) - rr["by_tool"].get(t, 0)
                       for t, delta in b["save_by_tool"].items())
            item = summaries[(*locator, i)]
            assert (item["score"], item["terminal"]) == (b["score"], b["stop"])
            for metric, column in (("generation", "save_gen"), ("prompt", "save_prompt"),
                                   ("actor", "save_actor"), ("tools", "save_tools")):
                assert u[metric] + z[metric] - rr[metric] == b["save"][metric] == int(item[column])
                medians[metric].append(b["save"][metric])
            assert int(item["save_gen"]) / 3146 == float(item["save_gen_div_3146"])
        assert {m: statistics.median(v) for m, v in medians.items()} == books["median_save"]
        name = "__".join(locator[1:]) + ".md"
        path = ROOT / "ROUND_02" / name
        assert path.stat().st_size > 1000
        linked.add(path)
        results[locator] = path
    assert len(linked) == 20 and states == {"C": 20, "W": 11, "N": 49}
    assert sha((ROOT / "RULES_V3.md").read_bytes()) == "b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774"
    for file in ROOT.rglob("*"):
        if file.is_dir() or file.suffix.lower() not in {".md", ".jsonl", ".csv", ".json"}:
            continue
        scan(file.read_bytes(), file)
        if file.suffix != ".md":
            continue
        for link in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8-sig")):
            if "://" in link or link.startswith("#"):
                continue
            relative = PurePosixPath(link.split("#", 1)[0])
            target = (file.parent / relative).resolve()
            assert target.is_relative_to(ROOT) and target.exists(), (file, link)
    print(f"20 cases, 80 rollouts, 100 raw SHAs, 320 cost deltas, 80 medians, {dict(states)}")
    print(f"Raw gzip bytes: {sum(r['archive_bytes'] for r in manifest_rows)}")
    print("All local report links resolve and no scanned secret signatures were found.")

if __name__ == "__main__":
    main()

