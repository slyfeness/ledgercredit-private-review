"""Score archived DS-CMP-02 answers with the candidate extraction and prompt."""
import collections
import concurrent.futures
import csv
import hashlib
import json
import time
from pathlib import Path

from judges import api, replicas

def load(path):
    return json.loads(Path(path).read_bytes())

def save(path, value):
    path = Path(path)
    temporary = path.with_suffix(".pending")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n")
    temporary.replace(path)

tasks = load("judge_inputs.json")
prompt = Path("candidate.txt").read_text().rstrip("\n")
archive = Path("judge_replay")
archive.mkdir(exist_ok=True)

def evaluate(entry):
    output = archive / f"{entry['uid']}.json"
    if output.is_file():
        return load(output)
    if entry["skip"] and not entry.get("control"):
        result = {"label": False, "skip": entry["skip"]}
    else:
        # Submit both negative control categories even when the pipeline would skip them.
        index = int(entry["uid"].split("-")[-1]) if entry.get("control") else entry["rep"]
        replica = replicas[index % 2]
        body = {
            "model": replica,
            "messages": [
                {"role":"system", "content":prompt},
                {"role":"user", "content":json.dumps(entry["item"], ensure_ascii=False)},
            ],
            "temperature": 0.0,
            "max_tokens": 8,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        began = time.monotonic()
        reply = api(replica, body)
        answer = reply["choices"][0]["message"].get("content") or ""
        label = answer.strip().casefold().rstrip(".")
        result = {"label": label == "yes" if label in ("yes", "no") else None,
                  "seconds": time.monotonic()-began, "request": body, "raw": reply}
    save(output, result)
    return result

t0 = time.monotonic()
changed = []
details = []
failures = []
counts = collections.Counter()
controls = collections.Counter()
controls_total = collections.Counter()
skips = collections.Counter()
with concurrent.futures.ThreadPoolExecutor(32) as pool:
    for i, (task, result) in enumerate(zip(tasks, pool.map(evaluate, tasks), strict=True), 1):
        if i % 400 == 0:
            print("checked", i, round(time.monotonic() - t0, 1), flush=True)
        label = result["label"]
        if label is None:
            failures.append(task["uid"])
        if task.get("control"):
            kind = task["control"]
            controls_total[kind] += 1
            if label is False:
                controls[kind] += 1
            details.append(dict(uid=task["uid"], qid=task["qid"], kind=kind,
                                **task["item"], old_label=task["label_old"],
                                candidate_model_label=label,
                                candidate_pipeline_label=False if task["skip"] else label))
            continue
        if result.get("skip"):
            skips[result["skip"]] += 1
        old = task["label_old"]
        counts[f"{old}→{label}"] += 1
        if label == old:
            continue
        item = task["item"]
        changed.append(dict(qid=task["qid"], rep=task["rep"], question=item["question"],
                            reference=json.dumps(item["reference"],ensure_ascii=False),
                            answer=item["answer"], old_label=old,new_label=label,
                            old_extracted_answer=task["old_answer"],old_skip=task["old_skip"],
                            new_skip=task["skip"]))

fields = ["qid","rep","question","reference","answer","old_label","new_label",
          "old_extracted_answer","old_skip","new_skip"]
with Path("CHANGED.tsv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
    writer.writeheader()
    writer.writerows(changed)
save("CONTROLS.json", details)
extraction = load("extraction_changes.json")
stats = {
    "n":3200, "changed":len(changed), "counts":counts, "skipped":skips,
    "parse_failures":failures, "new_extract":len(extraction),
    "control_total":controls_total, "control_rejected":controls, "wall":time.monotonic()-t0,
}
save("REPLAY.json", stats)
text = f"""# IS-FILTER-01 裁判复测

在 DS-CMP-02 的 3,200 条存档上用候选提示复测。两侧均用 27B、温度 0、关思考和单次判定。无答案及触发既定候选规则的轨迹按原规则计 0。复测用时 {stats['wall']:.1f} 秒（不含加载），无法解析 {len(failures)} 条。

原提取正则遇到思考中的字面 <answer> 时可能横跨 </think>，把之后的答卷标签吞进答案。候选提取从最后一个起始标签开始配对，遇到思考边界则关闭未完成的配对，保留最后一对闭合标签。提取结果变化 {len(extraction)} 条。

|旧判 → 新判|条数|
|---|---:|
|错 → 对|{counts['False→True']}|
|对 → 错|{counts['True→False']}|
|对 → 对|{counts['True→True']}|
|错 → 错|{counts['False→False']}|

32 条历史负对照直接送入候选模型。并列候选拒绝 {controls['mixed']}/16，错配答案拒绝 {controls['wrong']}/16。按运行规则过滤后的结果也逐条记录。

CHANGED.tsv 只列判定发生变化的条目，含题目、标准答案、作答、两边标签和提取差异。负对照见 CONTROLS.json。候选提示在 candidate.txt。
"""
Path("REPLAY.md").write_text(text)
outputs = ["CHANGED.tsv", "CONTROLS.json", "REPLAY.json", "REPLAY.md", "candidate.txt"]
with Path("REPLAY.sha256").open("w") as handle:
    for filename in outputs:
        with Path(filename).open("rb") as payload:
            handle.write(f"{hashlib.file_digest(payload, 'sha256').hexdigest()}  {filename}\n")
print(json.dumps(stats,ensure_ascii=False), flush=True)
if failures:
    raise RuntimeError(f"{len(failures)} responses could not be parsed")
