"""Private v11 execution wrapper. The supplied ledger owns all mechanism rules."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
import http.client
import json
import os
import re
import sys
import unicodedata

from v113_normalize import ledger, normalize_action, normalize_b2, checked_b2
from v113_cache import same_answer, prefix_delta, prefix_snapshot
from holdout_types import load_types
from holdout_finalize import finish_ledger


IDS = ("270", "299", "319", "301", "405", "183", "233", "342")
PHASES = ("A1", "A2", "B2")
HASHES = {
    "prompt_v114_A1.txt": "2a99a5a53d4c066889afe4354151afc2736df578e8772cd0852002bdaec05991",
    "prompt_v114_A2.txt": "eee439c7a043d20c3e1d417c5dc09a0497029bbb5f2dce932354ba2d5901a4dc",
    "prompt_v114_B2.txt": "8355881ae43e4e2b961439a80ade1fb60af8f737fd99293f7574d3070ae28844",
    "ledger_v113.py": "1fb68e5bd5843206be34b39a8e40b64b0b0b028fa6e827a9fcff9cee335ebbea",
    "CONDITIONS_holdout.json": "9bf6ac67b43daf71a6456db1ca88aea536eb2648882aeef2aec4aea748f98c1a",
    "split.json": "f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67",
}
WIRE = {"model": "gpt-oss-120b", "temperature": 0, "seed": 2026112004,
        "reasoning_effort": "medium", "max_tokens": 16384, "timeout_seconds": 1800}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(content, encoding="utf-8", newline="\n")
    tmp.replace(path)


def validate(phase, value, conditions, sentences, *, fresh=frozenset(), earlier=frozenset()):
    errors = []
    if not isinstance(value, dict):
        return ["JSON 根节点应是对象"]

    def string(row, key, optional=False):
        val = row.get(key)
        if not isinstance(val, str) or (not optional and not val.strip()):
            errors.append(f"{key} 应是{'可空' if optional else '非空'}字符串")

    def ids(row, key, allowed=None, nonempty=False):
        val = row.get(key)
        if (not isinstance(val, list) or (nonempty and not val)
                or any(not isinstance(i, str) for i in val)):
            errors.append(f"{key} 应是字符串数组" + ("且不能为空" if nonempty else ""))
        elif allowed is not None:
            invalid = sorted(set(val) - allowed)
            if invalid:
                errors.append(f"{key} 包含不在本请求范围内的编号：{', '.join(invalid)}")
        return val

    def enum(row, key, allowed):
        if row.get(key) not in allowed:
            errors.append(f"{key} 的值必须为 {' / '.join(allowed)}")

    def rows(row, key):
        val = row.get(key)
        if not isinstance(val, list) or any(not isinstance(r, dict) for r in val):
            errors.append(f"{key} 应是对象数组")
            return []
        return val

    if phase == "A1":
        for row in rows(value, "targets"):
            string(row, "object")
            ids(row, "conditions", conditions)

            ids(row, "ids", sentences)
        string(value, "looking_for")
        enum(value, "plan_match", ("一致", "不一致", "思考没说"))
        ids(value, "plan_ids", sentences)
        string(value, "plan_note", optional=True)
    elif phase == "A2":
        facts = rows(value, "facts")
        if len(facts) > 6:
            errors.append("facts 不能超过 6 条")
        for row in facts:
            string(row, "fact")
            string(row, "about")
            ids(row, "ids", sentences, nonempty=True)
            enum(row, "strength", ("直接", "推断"))
            for item in rows(row, "conditions"):
                if not isinstance(item.get("id"), str) or item["id"] not in conditions:
                    errors.append(f"conditions 包含不在清单内的编号：{item.get('id')}")
                enum(item, "effect", ("支持", "冲突"))
    return list(dict.fromkeys(errors))


def checked(folder, phase, prompt, body, cfg, check, send):
    attempts = []
    errors = []
    for number in range(1, 4):
        payload = {**body, "上一次校验错误": errors} if errors else body
        parsed, error, receipts = send(folder, f"{phase}.try{number}", prompt, payload, cfg, max_retries=0)
        receipt, = receipts
        errors = [error] if error else check(parsed)
        attempts.append({"attempt": number, "errors": errors, "receipt": receipt})
        if not errors:
            return {"passed": True, "parsed": parsed, "attempts": attempts}
    return {"passed": False, "parsed": None, "attempts": attempts}


def materialize(value, docs, step):
    result = []
    for i, fact in enumerate((value or {}).get("facts", []), 1):
        sources = [docs[x] for x in fact["ids"]]
        docids = list(dict.fromkeys(d["docid"] for d in sources))
        result.append({"key": f"E{i}@{step}", "doc": " / ".join(docids), "sents": fact["ids"],
                       "text": " ".join(d["text"] for d in sources),
                       **{k: fact[k] for k in ("fact", "about", "conditions", "strength")}})
    return result


def prepare_returns(steps):
    seen = {}
    rows, texts = {}, {}
    for step in steps:
        new, old, all_text, citations = [], [], [], {}
        for call in step["returns"]:
            if not call["fed_to_model"]:
                continue
            for doc in call["returned"]:
                docid = str(doc["docid"])
                if "sentences" in doc:
                    sentences = doc["sentences"]
                    if docid not in seen:
                        new.append(doc)
                        for sentence in sentences:
                            citations[sentence["id"]] = {"docid": docid, "text": sentence["text"]}
                    else:
                        old.append(doc["title"])
                    seen[docid] = sentences
                else:
                    old.append(doc["title"])
                    sentences = seen[docid]
                all_text.extend(s["text"] for s in sentences)
        rows[step["step"]] = {"新文档": new, "之前见过": old, "citations": citations}
        texts[step["step"]] = " ".join(all_text)
    return rows, texts


def chain_names(chain):
    return [name for name in [chain["answer"], *(row["object"] for row in chain["linked"])] if name]


def mark_new(documents, names):
    def normalized(text):
        text = unicodedata.normalize("NFKC", text).casefold()
        return " ".join(re.findall(r"[^\W_]+", text))
    needles = {normalized(n) for n in names if n and n != ledger.UNKNOWN} - {""}
    marked = []
    for doc in documents:
        sentences = []
        for row in doc["sentences"]:
            words = f" {normalized(row['text'])} "
            mark = "★ " if any(f" {name} " in words for name in needles) else ""
            sentences.append({"id": row["id"], "text": mark + row["text"]})
        marked.append({"docid": doc["docid"], "title": doc["title"], "sentences": sentences})
    return marked


def execute(work, case, metadata, variant, url, prompts, send):
    conditions = case["conditions"]
    ids = {x["id"] for x in conditions}
    tid = case["trajectory_id"]
    records = {"query_id": case["query_id"], "group": case["group"],
               "conditions": [x["id"] for x in conditions], "steps": []}
    base = {"题目原文": metadata["question"], "条件清单": conditions}
    calls_by_step = []
    journal = {}
    known, excluded, adopted = {}, {}, set()
    inputs, returns_text = prepare_returns(case["steps"])
    cfg = {**WIRE, "url": url}
    for index, step in enumerate(case["steps"]):
        t = step["step"]
        folder = work / "attempts" / tid / variant / f"{t:03}"
        prefix = ledger.run(records, {k: v for k, v in returns_text.items() if k < t})
        last = prefix["steps"][-1] if prefix["steps"] else {}
        chain = last.get("chain", {"answer": None, "linked": []})
        common = {**base, "前文摘要": ledger.summary_lines(records, prefix)}
        state = {"答案链": chain, "已排除对象": list(excluded)}
        a1 = checked(folder, "A1", prompts["A1"], {**common, "当前状态": {
            **state, "已出现过的对象": list(known),
            "当前答案的条件状态": last.get("view", {c: ("○", [], False) for c in ids})},
            "调用前思考": step["before"], "本次查询": step["queries"]}, cfg,
            lambda x: validate("A1", x, ids, {r["id"] for r in step["before"]}), send)
        action, discarded = normalize_action(a1["parsed"] or {}, metadata["question"], ids, known)
        a1["discarded_restrictions"] = discarded
        a1["normalized"] = action
        targets = action.get("targets", [])
        docs = inputs[t]
        names = [x["object"] for x in targets] + chain_names(chain)
        a2 = checked(folder, "A2", prompts["A2"], {**common, "当前状态": state, "本步目标": action,
            "本次查询": step["queries"], "本次返回": {
                "新文档": mark_new(docs["新文档"], names), "之前见过": docs["之前见过"]}}, cfg,
            lambda x: validate("A2", x, ids, set(docs["citations"])), send)
        evidence = materialize(a2["parsed"], docs["citations"], t)
        earlier = []
        for key, ev in journal.items():
            row = {k: ev[k] for k in ("key", "about", "fact")}
            row["已采纳"] = key in adopted
            if key not in adopted:
                row["text"] = ev["text"]
            earlier.append(row)
        b2_input = {**common, "上一步状态": state, "本步证据": evidence, "之前全部证据": earlier,
                    "下一轮思考": step["after"] or step["after_marker"],
                    "所问对象类型": metadata["answer_type"],
                    "另一套抽取记录给出的此刻的主要候选": step["candidate_after"] or "无"}
        if index + 1 < len(case["steps"]):
            b2_input["下一次查询"] = case["steps"][index + 1]["queries"]
        else:
            b2_input["正式答案"] = step["final_sentences"]
        b2 = checked_b2(folder, prompts["B2"], b2_input, cfg, ids,
                        {r["id"] for r in step["after"] + step["final_sentences"]},
                        {r["key"] for r in evidence}, set(journal) - adopted, send)
        reaction = b2["parsed"] or {}
        verdicts = {v["id"]: {k: v[k] for k in ("verdict", "reason")} for v in reaction.get("evidence", [])}
        earlier_keys = [r["id"] for r in reaction.get("earlier_adopted", [])]
        row = {"step": t, "targets": targets, "plan_match": action.get("plan_match"),
               "query": " | ".join(step["queries"]), "new_docs": step["new_docs"], "old_docs": step["old_docs"],
               "strict": step["strict"], "evidence": evidence, "verdicts": verdicts,
               "earlier_adopted": earlier_keys, "excluded": reaction.get("excluded", []),
               "answer_chain": reaction.get("answer_chain"), "assertions": reaction.get("assertions", []),
               "unjudged_evidence": b2["unjudged_evidence"]}
        journal.update({e["key"]: e for e in evidence})
        adopted.update(earlier_keys)
        adopted.update(k for k, v in verdicts.items() if v["verdict"] == "采纳")
        excluded.update(dict.fromkeys(v["object"] for v in row["excluded"]))
        known.update(dict.fromkeys(n for n in names + [ev["about"] for ev in evidence]
                                   + (chain_names(row["answer_chain"]) if row["answer_chain"] else [])
                                   if n and n != ledger.UNKNOWN))
        records["steps"].append(row)
        calls = dict(zip(PHASES, (a1, a2, b2)))
        calls_by_step.append({"step": t, "calls": calls, "record": row,
                              "未判": [phase for phase, call in calls.items() if not call["passed"]]})
    result = finish_ledger(records, returns_text, metadata["gold"], metadata["t_belief"])
    for row, result_step in zip(calls_by_step, result["steps"], strict=True):
        row["derived"] = result_step
    atomic(work / "results" / "CHAIN" / tid / f"{variant}.md",
           ledger.render(records, result, f"{tid} · {variant}"))
    atomic(work / "results" / "STATE" / tid / f"{variant}.jsonl",
           "".join(dump(r) + "\n" for r in calls_by_step))
    return calls_by_step, records, result


def frozen_inputs(control, work):
    for name, expected in HASHES.items():
        path = (work if name.endswith(".json") else control) / name
        if digest(path) != expected:
            raise ValueError(f"Frozen SHA-256 mismatch: {name}")
    split = read(work / "split.json")
    train, test = (set(map(str, split[key])) for key in ("train", "test"))
    if (len(train), len(test)) != (664, 166) or train & test or not set(IDS) <= train:
        raise ValueError("Frozen training-split check failed")
    prompts = {phase: (control / f"prompt_v114_{phase}.txt").read_bytes().decode("utf-8") for phase in PHASES}
    manifest, metadata = (read(work / name) for name in ("INPUT_MANIFEST.json", "METADATA.json"))
    conditions = read(work / "CONDITIONS_holdout.json")
    cases = []
    for q in IDS:
        tid = q + "__rep1"
        entry = manifest["source"][tid]
        path = work / "prepared" / f"{tid}.json"
        if digest(path) != entry["prepared_sha256"]:
            raise ValueError(f"Prepared SHA-256 mismatch for {tid}")
        case = read(path)
        if case["trajectory_id"] != tid or case["conditions"] != conditions[q] or len(case["steps"]) != entry["steps"]:
            raise ValueError(f"Frozen input identity mismatch for {tid}")
        if sha256(metadata[q]["question"].encode()).hexdigest() != metadata[q]["question_sha256"]:
            raise ValueError(f"Question identity mismatch for {tid}")
        cases.append(case)
    if sum(len(case["steps"]) for case in cases) != 69:
        raise ValueError("Expected 69 prepared steps")
    return cases, metadata, prompts


def endpoints(work):
    receipt = read(work / "SERVICE_RECEIPT.json")
    if (receipt["job"], receipt["tp"], receipt["replicas"], receipt["eager"], receipt["prefix_cache"]) != (
            os.environ["SLURM_JOB_ID"], 1, 4, False, True) or receipt["job"] != "198830":
        raise ValueError("Unexpected service layout")
    urls = receipt["endpoints"]
    if len(set(urls)) != 4:
        raise ValueError("Expected 4 distinct service addresses")
    for url in urls:
        parsed = urlsplit(url)
        if (parsed.scheme, parsed.hostname, parsed.path) != ("http", "127.0.0.1", "/v1"):
            raise ValueError("Expected a loopback Judge")
        conn = http.client.HTTPConnection("127.0.0.1", parsed.port, timeout=8)
        try:
            conn.request("GET", "/v1/models")
            res = conn.getresponse()
            if res.status != 200 or not any(x["id"] == WIRE["model"] for x in json.loads(res.read())["data"]):
                raise ValueError("Loopback endpoint not ready")
        finally:
            conn.close()
    return urls


def to_report(work, runs, elapsed):
    report = ["# v11.4 留出验证运行记录", "", "| 调用 | 通过 | 重试 | 截断 | 未判 |",
              "|---|---:|---:|---:|---:|"]
    counts = {}
    for phase in PHASES:
        calls = [row["calls"][phase] for rows in runs.values() for row in rows]
        passed = sum(r["passed"] for r in calls)
        retries = sum(len(r["attempts"]) - 1 for r in calls)
        truncated = sum(a["receipt"]["finish_reason"] == "length" for r in calls for a in r["attempts"])
        counts[phase] = {"passed": passed, "total": len(calls), "retries": retries, "truncated": truncated,
                         "unjudged": len(calls) - passed}
        report.append(f"| {phase} | {passed}/{len(calls)} | {retries} | {truncated} | {len(calls) - passed} |")
    steps = [row for rows in runs.values() for row in rows]
    rejected = sum(len(r["calls"]["A1"]["discarded_restrictions"]) for r in steps)
    normalized = sum(r["calls"]["B2"]["normalized_fields"] for r in steps)
    unjudged_evidence = sum(len(r["calls"]["B2"]["unjudged_evidence"]) for r in steps)

    cache = read(work/"CACHE.json")
    summary = (f"前缀缓存已开启。四副本 token 加权命中率 {cache['hit_rate']:.2%}"
               f"（{cache['hits']:,}/{cache['queries']:,}）。")
    report += ["", summary, "", f"A1 丢弃限定 {rejected} 条。B2 归一字段 {normalized} 个（含重试回执）。",
               f"B2 未判证据 {unjudged_evidence} 条。", "",
               "| 轨迹 | 档位一致 | 答案本身一致 | 文件 |", "|---|---:|---:|---|"]
    agreement = {}
    for q in IDS:
        tid = q + "__rep1"
        left, right = runs[tid, "a"], runs[tid, "b"]
        pairs = [(a["derived"], b["derived"]) for a, b in zip(left, right, strict=True)]
        tier = sum(a["tier"] == b["tier"] for a, b in pairs)
        same = sum(same_answer(a["chain"]["answer"], b["chain"]["answer"]) for a, b in pairs)
        agreement[tid] = {"tier": tier, "answer_chain": same, "steps": len(pairs)}
        links = " · ".join(f"[{kind} {v}]({kind}/{tid}/{v}.{ext})"
                           for kind, ext in (("CHAIN", "md"), ("STATE", "jsonl")) for v in ("a", "b"))
        report.append(f"| {tid} | {tier}/{len(pairs)} | {same}/{len(pairs)} | {links} |")
    total = {k: sum(row[k] for row in agreement.values()) for k in ("tier", "answer_chain", "steps")}
    report += [f"| 合计 | {total['tier']}/{total['steps']} | {total['answer_chain']}/{total['steps']} | |",
               "", "仅比较当前答案，两边都为空记为一致。有名字时用 ledger 的 same() 比较。", ""]
    atomic(work / "results" / "REPORT.md", "\n".join(report))
    return {"counts": counts, "agreement": agreement, "aggregate": total, "seconds": round(elapsed, 2),
            "discarded_restrictions": rejected, "normalized_b2_fields": normalized,
            "unjudged_evidence": unjudged_evidence}


def main(control, work):
    from chain_extractor_v2 import judge
    began = monotonic()
    cases, metadata, prompts = frozen_inputs(control, work)
    types = load_types(work.parent,IDS)
    for q in IDS:
        metadata[q]["answer_type"] = types[q]
    service = endpoints(work)
    resume = work/"RESUME_BASELINE.json"
    before_cache = read(resume) if resume.is_file() else prefix_snapshot(service)
    if resume.is_file():
        from holdout_resume import replay as judge
    scheduled = []
    pending = [0] * len(service)
    for case in sorted(cases, key=lambda case: -len(case["steps"])):
        for variant in ("a", "b"):
            server = min(range(len(service)), key=pending.__getitem__)
            pending[server] += len(case["steps"])
            scheduled.append((case, variant, service[server]))
    runs = {}
    with ThreadPoolExecutor(max_workers=len(scheduled)) as pool:
        jobs = {pool.submit(execute, work, case, metadata[case["query_id"]], variant, url, prompts, judge):
                (case["trajectory_id"], variant) for case, variant, url in scheduled}
        for job in as_completed(jobs):
            label = jobs[job]
            rows, _, _ = job.result()
            runs[label] = rows
            print(*label, len(rows), flush=True)
    cache = prefix_delta(before_cache,prefix_snapshot(service))
    atomic(work/"CACHE.json",dump(cache)+"\n")
    metrics = to_report(work, runs, monotonic() - began)
    metrics["prefix_cache"] = cache
    metrics.update({"runs": len(runs), "stages": sum(len(rows) for rows in runs.values()),
                    "model_requests": sum(len(call["attempts"]) for rows in runs.values()
                                          for row in rows for call in row["calls"].values())})
    atomic(work / "RUN_RECEIPT.json", dump(metrics) + "\n")
    print(dump(metrics), flush=True)


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
