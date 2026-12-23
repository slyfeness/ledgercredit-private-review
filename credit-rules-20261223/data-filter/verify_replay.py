"""Reconcile replay results with the archived DS-CMP-02 labels and controls."""
import collections
import csv
import json
from pathlib import Path

from judges import skip_reason, replicas

def load(path):
    return json.loads(Path(path).read_bytes())

tasks = load("judge_inputs.json")
stats = load("REPLAY.json")
with Path("CHANGED.tsv").open(encoding="utf-8", newline="") as stream:
    table = list(csv.DictReader(stream, delimiter="\t"))
assert len(tasks) == 3232 == len(list(Path("judge_replay").glob("*.json")))
assert len(table) == stats["changed"]
judge_counts = collections.Counter()
changes = set()
parse_failures = []
examples = collections.Counter()
for entry in tasks:
    result = load(Path("judge_replay") / f"{entry['uid']}.json")
    if "request" in result:
        request = result["request"]
        assert json.loads(request["messages"][1]["content"]) == entry["item"]
        assert request["temperature"] == 0 and not request["chat_template_kwargs"]["enable_thinking"]
        assert request["messages"][0]["content"] == Path("candidate.txt").read_text().rstrip("\n")
        assert request["model"] in replicas
        judge_counts[request["model"]] += 1
    else:
        assert not entry.get("control") and result["label"] is False
        assert result["skip"] == skip_reason(entry["item"])
    if result["label"] is None:
        parse_failures.append(entry["uid"])
    if entry.get("control"):
        continue
    if entry["label_old"] != result["label"]:
        changes.add((entry["qid"], str(entry["rep"])))
    # Count the previously flagged examples using exact casefolded forms.
    pair = (entry["item"]["answer"].casefold(), entry["item"]["reference"][0].casefold())
    wanted = {
        ("turbo debugger", "borland turbo debugger"): "Turbo Debugger",
        ("supreme court of ireland", "the supreme court"): "Supreme Court",
        ("1665-1666", "1665"): "1665-1666",
        ("less than a mile", "less than a mile to the east"): "less than a mile",
        ("pulmonaria obscura", "pulmonaria obscura"): "Pulmonaria obscura",
        ("canada", "canada"): "Canada",
    }.get(pair)
    if wanted and (wanted not in ("Canada", "Pulmonaria obscura") or entry["old_answer"] != entry["item"]["answer"]):
        examples[(wanted, entry["label_old"], result["label"])] += 1

assert changes == {(x["qid"],x["rep"]) for x in table}
assert parse_failures == stats["parse_failures"]
for name,count in judge_counts.items():
    # Compare against successful HTTP transactions. Each input was scored once.
    logs = list(Path("logs").glob(f"{name}.*.log"))
    http_ok = sum(p.read_text().count('POST /v1/chat/completions HTTP/1.1" 200 OK') for p in logs)
    assert http_ok == count, (name,http_ok,count)
print("verified rollouts=3200 controls=32", "successful HTTP", dict(judge_counts))
print("specific examples", dict(examples))
