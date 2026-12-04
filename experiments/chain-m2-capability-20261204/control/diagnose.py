"""Controlled M2 comparison using the same archival positions for all arms."""
from collections import defaultdict
import json
import re

from narr49 import legacy_units, observation_rows, literal_spans


HEADER = re.compile(r"^\s*(?:[-#*]+\s*)?[\[【]\s*(材料|认知|查询)\s+([OTQ]\d+(?:\.\d+)?)(?:\s*[/／]\s*([^\]】]+))?\s*[\]】]\s*$", re.M)
FIELD = re.compile(r"^\s*(?:[-*]\s*)?(相关需求及对象|相关需求|相关对象|材料内容|关键原文|实际认知|下一步理由与计划|关键原话|实际搜索目标)\s*[:：]\s*", re.M)
KINDS = {"材料": "observation", "认知": "cognition", "查询": "query"}


def segments(trace, stop):
    units = legacy_units(trace, stop)
    for i, unit in enumerate(units):
        unit["segment"] = f"T{i}"
        # These archived Final views duplicate the formal text as an exact terminal suffix.
        answer = unit["answer"]
        if answer and unit["text"].endswith(answer):
            unit["text"] = unit["text"][:-len(answer)].rstrip()
            unit["final_suffix_deduplicated"] = True
    return units


def payload_blocks(trace, stop, first, last, lane):
    units = segments(trace, stop)
    observations = observation_rows(trace)
    blocks = []
    for call in range(first, last + 1):
        unit = units[call - 1]
        blocks.append({"kind": "cognition", "id": unit["segment"], "text": unit["text"],
                       "unit": unit["id"]})
        for k, action in enumerate(unit["queries"], 1):
            query_id = f"Q{call}" + (f".{k}" if len(unit["queries"]) > 1 else "")
            blocks.append({"kind": "query", "id": query_id, "text": action["query"],
                           "source": action["id"]})
        firings = observations[call]["firings"]
        if not firings:
            blocks.append({"kind": "observation", "id": f"O{call}", "doc": "",
                           "status": "no_archived_documents", "text": ""})
        for document in firings:
            blocks.append({"kind": "observation", "id": f"O{call}", "doc": document["doc"],
                           "title": document["title"], "source": document["id"],
                           "status": document["status"], "text": document["text"],
                           "repeat_of": document["repeat_of"]})
    if last == len(trace["stages"]) and units and units[-1]["kind"] != "tool":
        unit = units[-1]
        blocks.append({"kind": "cognition", "id": unit["segment"], "text": unit["text"],
                       "unit": unit["id"], "formal_answer": unit["answer"]})
    if lane == "evidence":
        return [b for b in blocks if b["kind"] == "observation"]
    if lane == "cognition":
        return [b for b in blocks if b["kind"] != "observation"]
    return blocks


def parse_natural(text):
    matches = list(HEADER.finditer(text))
    records = []
    for i, head in enumerate(matches):
        body = text[head.end(): matches[i + 1].start() if i + 1 < len(matches) else len(text)].strip()
        fields = list(FIELD.finditer(body))
        values = {field.group(1): body[field.end(): fields[j+1].start() if j+1 < len(fields) else len(body)].strip()
                  for j, field in enumerate(fields)}
        records.append({"kind": KINDS[head[1]], "id": head[2], "doc": (head[3] or "").strip(),
                        "fields": values, "body": body})
    return records


def parse_structured(data, lane):
    def array(value):
        return value if isinstance(value, list) else []

    out = []
    for row in array(data.get("records")):
        if not isinstance(row, dict):
            continue
        if lane == "evidence":
            out.append({"kind": "observation", "id": row.get("observation"), "doc": row.get("doc", ""),
                        "fields": {"相关需求": "、".join(map(str, array(row.get("needs")))),
                                   "相关对象": str(row.get("object", "")),
                                   "材料内容": str(row.get("text", "")),
                                   "关键原文": row.get("quotes") or []},
                        "body": json.dumps(row, ensure_ascii=False)})
        else:
            out.append({"kind": "cognition", "id": row.get("segment"), "doc": "",
                        "fields": {"相关需求及对象": "、".join(map(str, array(row.get("needs")) +
                                                                      array(row.get("objects")))),
                                   "实际认知": str(row.get("cognition", "")),
                                   "下一步理由与计划": str(row.get("next_plan", "")),
                                   "关键原话": row.get("quotes") or []},
                        "body": json.dumps(row, ensure_ascii=False)})
    for row in array(data.get("query_targets")):
        if isinstance(row, dict):
            out.append({"kind": "query", "id": row.get("query"), "doc": "",
                        "fields": {"实际搜索目标": str(row.get("text", ""))},
                        "body": json.dumps(row, ensure_ascii=False)})
    return out


def normalize_id(value, kind):
    raw = str(value or "").strip().upper()
    prefix = {"observation": "O", "cognition": "T", "query": "Q"}[kind]
    if raw.isdecimal():
        raw = prefix + raw
    match = re.fullmatch(r"([OTQ])0*(\d+)(\.\d+)?", raw)
    if match and match[1] == prefix:
        return prefix + str(int(match[2])) + (match[3] or "")
    return raw


def quote_items(value):
    if isinstance(value, list):
        return [x.strip() for x in value if isinstance(x, str) and x.strip()]
    if not isinstance(value, str):
        return []
    return [line.strip().strip("-* >").strip('“”"') for line in value.splitlines()
            if line.strip().strip("-* >").strip('“”"') and line.strip() not in ("无", "无。", "—")]


def reconstruct(trace, needs, stop, results):
    accepted, issues, records = defaultdict(list), defaultdict(int), []
    ids = {x["id"] for x in needs["needs"]}
    seen_cognition = set()
    for blocks, output in results:
        catalog = defaultdict(list)
        for b in blocks:
            catalog[b["kind"], b["id"]].append(b)
        for raw in output:
            record = dict(raw, status="located", issues=[])
            identity = normalize_id(raw["id"], raw["kind"])
            if str(raw["id"]) != identity:
                record["id_as_reported"] = raw["id"]
            record["id"] = identity
            candidates = catalog[raw["kind"], identity]
            if not candidates:
                record["status"] = "out_of_scope"
            elif raw["kind"] == "observation":
                found = [x for x in candidates if str(x.get("doc", "")) == str(raw["doc"])]
                record["source"] = found[0].get("source") if len(found) == 1 else None
                if len(found) == 1:
                    candidates = found
                elif not raw["doc"] and not raw["fields"].get("关键原文"):
                    record["status"] = "stage_level_prose"
                    candidates = []
                else:
                    record["status"] = "unresolved_document"
                    candidates = []
            if raw["kind"] == "cognition" and record["status"] == "located":
                if identity in seen_cognition:
                    record["status"] = "duplicate_thought_record"
                seen_cognition.add(identity)
            f = record["fields"]
            if not f:
                record["issues"].append("no_recognized_fields")
            record["needs"] = sorted(set(re.findall(r"\bC\d+\b", f.get("相关需求", f.get("相关需求及对象", "")))) & ids)
            record["quote_audit"] = [
                {"quote": quote, "sources": [b["id"] + ("/"+str(b["doc"]) if "doc" in b else "")
                                             for b in candidates if literal_spans(quote, b["text"])],
                 "formal_answer_match": any(literal_spans(quote, b.get("formal_answer", "")) for b in candidates)}
                for quote in quote_items(f.get("关键原文", f.get("关键原话", "")))
            ]
            if any(not q["sources"] and not q["formal_answer_match"] for q in record["quote_audit"]):
                record["issues"].append("unmatched_quote")
            record["uid"] = f"R{len(records)+1}"
            records.append(record)
            issues[record["status"]] += 1
            for issue in record["issues"]:
                issues[issue] += 1
            if record["status"] in ("located", "stage_level_prose") and f:
                accepted[raw["kind"], identity].append(record["uid"])
    units = segments(trace, stop)
    timeline = [{"call": s["n"], "planning_segment": units[i]["segment"],
                 "observed_queries": units[i]["queries"],
                 "query_target_records": [uid for (kind, identity), values in accepted.items()
                                          if kind == "query" and identity.split(".")[0] == f"Q{s['n']}"
                                          for uid in values],
                 "evidence_records": accepted["observation", f"O{s['n']}"],
                 "understanding_segment": units[i+1]["segment"] if i+1 < len(units) else None}
                for i, s in enumerate(trace["stages"])]
    return {"trajectory": trace["id"], "question": trace["question"], "needs": needs, "stop": stop,
            "submitted": trace["final"]["submitted"], "observations": observation_rows(trace),
            "segments": units, "timeline": timeline, "records": records, "checks": dict(issues),
            "by_need": {key: [r["uid"] for r in records if key in r["needs"] and
                              r["status"] in ("located", "stage_level_prose")] for key in sorted(ids)}}


def read_view(ledger):
    records = {r["uid"]: r for r in ledger["records"]}
    cog = {r["id"]: r["fields"] for r in records.values()
           if r["kind"] == "cognition" and r["status"] == "located"}
    def cell(text):
        return re.sub(r"\s+", " ", text.replace("|", "｜")).strip()

    lines = ["# " + ledger["trajectory"], "", ledger["question"], "",
             "| 步 | 为什么准备这样搜 | 实际搜了什么 | 搜索得到了什么 | 怎样理解返回 |",
             "| --- | --- | --- | --- | --- |"]
    for row in ledger["timeline"]:
        why, after = row["planning_segment"], row["understanding_segment"]
        queries = "；".join(q["query"] for q in row["observed_queries"])
        evidence = "；".join(records[i]["fields"].get("材料内容", "") for i in row["evidence_records"])
        parts = [str(row["call"]), cog.get(why, {}).get("下一步理由与计划", "未抽取"),
                 queries, evidence or "未抽取相关材料",
                 "无后续生成" if after is None else cog.get(after, {}).get("实际认知", "未抽取")]
        lines.append("| " + " | ".join(cell(p) for p in parts) + " |")
    lines += ["", f"终止：{ledger['stop']}", "", "## 需求索引", ""]
    for requirement in ledger["needs"]["needs"]:
        nid = requirement["id"]
        lines.append(f"- {nid} {requirement['text']}。{', '.join(ledger['by_need'][nid]) or '—'}")
    return "\n".join(lines) + "\n"
