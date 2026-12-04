"""Recover archived fragment labels in the reading view without semantic guessing."""
import json
from collections import defaultdict
from pathlib import Path
import re
import sys


def document_group(label, body, sources):
    refs = re.findall(r"(?<!\w)S\d+/D\d+(?!\w)", f"{label} {body}")
    if refs:
        return list(dict.fromkeys(s["doc"] for s in sources if s["source"] in refs))
    candidates = [re.sub(r"^(?:文档(?:编号)?|DocID|doc)\s*[:：]?\s*", "", x.strip(), flags=re.I)
                  for x in re.split(r"[,，、]", label)]
    if any(sum(s["doc"] == value for s in sources) != 1 for value in candidates):
        return []
    return list(dict.fromkeys(candidates))


def recover_headers(content, blocks):
    source = {b.get("source"): b for b in blocks if b["kind"] == "observation" and b.get("source")}
    pattern = re.compile(r"(?m)^([ \t]*(?:[-#*]+[ \t]*)?)"
                         r"[\[【]材料[ \t]+(S\d+/D\d+)(?:[ \t]*/[ \t]*([^\n\]】]+))?[\]】]")

    def replace(match):
        block = source.get(match[2])
        if not block:
            return match[0]
        stated = (match[3] or "").strip()
        if stated and document_group(stated, "", [block]) != [block["doc"]]:
            return match[0]
        return f"{match[1]}[材料 {block['id']} / {block['doc']}]"

    return pattern.sub(replace, content)


def separate_prose_sections(text):
    headers = list(re.finditer(r"(?m)^[ \t]*(?:[-#*]+[ \t]*)?"
                               r"[\[【](?:材料|认知|查询)[ \t]+[^\n\]】]+[\]】].*$", text))
    return [text[h.start():headers[i+1].start() if i+1 < len(headers) else len(text)]
            for i, h in enumerate(headers)]


def recover_structured_id(record, blocks):
    matches = [b for b in blocks if record["kind"] == b["kind"] == "observation"
               and b.get("source") == record["id"] and str(b["doc"]) == str(record["doc"])]
    if len(matches) == 1:
        return {**record, "id": matches[0]["id"], "id_as_reported": record["id"]}
    return record


def patch(ledger):
    from diagnose import quote_items
    from narr49 import literal_spans

    recovered = []
    for item in ledger["records"]:
        if item["kind"] != "observation" or item["status"] != "unresolved_document":
            continue
        call = int(item["id"][1:])
        sources = [{"source": d["id"], **d} for d in ledger["observations"][call]["firings"]]
        docs = document_group(item["doc"], item["body"], sources)
        if not docs or not item["fields"]:
            continue
        item["reading_scope"] = {"kind": "stage_scoped_source_group", "doc_ids": docs,
                                 "semantic_links_verified": False}
        # Keep the original status and inspect quotes only within the original observation.
        item["reading_quote_audit"] = [
            {"quote": q, "sources": [s["id"] for s in sources if s["doc"] in docs and literal_spans(q, s["text"])]}
            for q in quote_items(item["fields"].get("关键原文"))]
        ledger["timeline"][call-1]["evidence_records"].append(item["uid"])
        for nid in item["needs"]:
            ledger["by_need"][nid].append(item["uid"])
        recovered.append(item["uid"])
    ledger["reading_view_recovered_observations"] = recovered
    return ledger


def main(root):
    from diagnose import parse_natural, read_view, reconstruct
    from narr48 import load_traj
    from narr44 import load_needs

    manifest = json.loads((root / "manifest.json").read_bytes())["roster"]
    grouped, repairs = defaultdict(list), defaultdict(int)
    for receipt in sorted(root.glob("RAW/*/*/*/*.json")):
        data = json.loads(receipt.read_bytes())
        key = data["arm"], data["pass"], data["tid"]
        blocks = json.loads(data["messages"][1]["content"])["轨迹记录"]
        records = data.get("records", [])
        if data["arm"] != "D" and data["attempts"]:
            raw = data["attempts"][-1]["response"]["choices"][0]["message"].get("content") or ""
            converted = recover_headers(raw, blocks)
            sections = separate_prose_sections(converted)
            if sections:
                isolated = []
                for section in sections:
                    parsed = parse_natural(section)
                    if parsed:
                        isolated.extend(parsed)
                        continue
                    header = section.splitlines()[0]
                    kind = next(k for name, k in (("材料", "observation"), ("认知", "cognition"),
                                                  ("查询", "query")) if name in header)
                    isolated.append({"kind": kind, "id": header, "doc": "", "fields": {},
                                     "body": section.strip()})
                if isolated != records:
                    repairs[key] += 1
                records = isolated
            elif converted != raw:
                repairs[key] += 1
                records = parse_natural(converted)
        elif data["arm"] == "D":
            normalized = [recover_structured_id(record, blocks) for record in records]
            repairs[key] += int(normalized != records)
            records = normalized
        grouped[key].append((blocks, records))
    for (arm, ps, tid), items in grouped.items():
        path = root / "OUT" / arm / ps / tid / "LEDGER.json"
        if not path.is_file():
            raise ValueError(f"Missing original assembly for {arm}/{ps}/{tid}")
        original = json.loads(path.read_bytes())
        track = load_traj(root / "inputs", tid)
        needs = load_needs(root / "needs" / (tid + ".json"))
        updated = patch(reconstruct(track, needs, manifest[tid]["stop"], items))
        updated["coverage"] = original["coverage"]
        updated["assembly_checks_before_reading_normalization"] = original.get(
            "assembly_checks_before_reading_normalization", original["checks"])
        updated["reformatted_request_headers"] = repairs[arm, ps, tid]
        path.write_text(json.dumps(updated, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        path.with_name("CHAIN.md").write_text(read_view(updated), encoding="utf-8")
        print("/".join(path.parts[-4:-1]), len(updated["reading_view_recovered_observations"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
