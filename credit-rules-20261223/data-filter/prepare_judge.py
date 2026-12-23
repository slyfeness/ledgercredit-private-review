"""Prepare candidate judge inputs from the archived final assistant messages."""
import collections
import json
import os
import re
from pathlib import Path

from judges import skip_reason

DS = Path(os.environ["D"])
BCP = Path(os.environ["B"])
ANSWER_TAG = re.compile(r"</?answer>|</?think>")

def candidate_answer(message):
    if message["role"] != "assistant":
        return ""
    body = message.get("content") or ""
    latest = ""
    start = None
    for match in ANSWER_TAG.finditer(body):
        tag = match.group()
        if tag == "<answer>":
            start = match.end()
        elif tag == "</answer>":
            if start is not None:
                latest = body[start:match.start()].strip()
            start = None
        else:
            start = None
    return latest

def load(path):
    return json.loads(Path(path).read_bytes())

assert candidate_answer({"role":"assistant", "content":"Use <answer> tags.</think>\n<answer>Canada</answer>"}) == "Canada"
assert candidate_answer({"role":"assistant", "content":"<answer>A</answer> <answer>B</answer>"}) == "B"
assert candidate_answer({"role":"assistant", "content":"<answer>A</think>"}) == ""
assert candidate_answer({"role":"tool", "content":"<answer>A</answer>"}) == ""
assert candidate_answer({"role":"assistant", "content":"<answer>A OR B</answer>"}) == "A OR B"
metadata = {v["qid"]: v for cohort in ("info","mus") for v in load(DS / f"{cohort}.json")}
tasks = []
for batch in sorted((DS / "batches").glob("*.json")):
    for row in load(batch)["rows"]:
        stats = row["stats"]
        qid, uid = stats["qid"], stats["uid"]
        previous = load(DS / "grades" / f"{uid}.json")
        assert isinstance(previous["label"], bool)
        meta = metadata[qid]
        item = dict(question=meta["question"], reference=meta["reference"], answer=candidate_answer(row["messages"][-1]))
        reason = skip_reason(item)
        tasks.append(dict(uid=uid, qid=qid, rep=stats["rep"], label_old=previous["label"],
                          old_answer=stats["answer"], old_skip=previous.get("skip"),
                          skip=reason, item=item))
assert len(tasks) == len({r["uid"] for r in tasks}) == 3200
controls = []
for line in (BCP / "run" / "extra.jsonl").read_bytes().splitlines():
    raw = json.loads(line)
    tag = raw["key"][:5]
    if tag not in ("mixed","wrong"):
        continue
    assert raw["large"] is False
    item = {key: raw[key] for key in ("question","reference","answer")}
    controls.append(dict(uid=f"control-{raw['i']}", qid=raw["key"][5:], control=tag, rep=0,
                         item=item, skip=skip_reason(item), label_old=raw["large"]))
assert collections.Counter(x["control"] for x in controls) == {"mixed":16,"wrong":16}
Path("judge_inputs.json").write_text(json.dumps(tasks + controls,ensure_ascii=False))
extracted = [r for r in tasks if r["old_answer"] != r["item"]["answer"]]
Path("extraction_changes.json").write_text(json.dumps(extracted,ensure_ascii=False,indent=2))
print("prepared",len(tasks),len(controls),"changed extraction",len(extracted),flush=True)
