"""Summarize the pilot without converting mechanical validity into quality scores."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median
import sys


def load(path):
    return json.loads(path.read_bytes())


def count_receipts(root, tokenizer=None):
    from service_backend_narr48 import parse

    kinds = defaultdict(Counter)
    seconds = defaultdict(list)
    for file in sorted(root.glob("RAW/*/*/*/*.json")):
        rec = load(file)
        totals = kinds[rec["kind"]]
        totals["requests"] += 1
        totals["final_json"] += int(rec["parsed"] is not None)
        totals["first_json"] += int(rec["attempts"][0]["valid"])
        totals["retries"] += len(rec["attempts"]) - 1
        seconds[rec["kind"]].append(rec["elapsed"])
        for attempt in rec["attempts"]:
            usage = attempt["raw_response"].get("usage") or {}
            details = usage.get("completion_tokens_details") or {}
            choice = attempt["raw_response"]["choices"][0]
            content = choice["message"].get("content")
            if isinstance(content, str):
                parsed = parse(content)
                totals["json_repaired"] += int(bool(parsed.get("repaired")))
                totals["json_parse_failure"] += int(parsed.get("parsed") is None)
            else:
                totals["json_parse_failure"] += 1
            totals["truncated"] += int(attempt["finish_reason"] == "length")
            totals["input_tokens"] += usage.get("prompt_tokens") or 0
            totals["output_tokens"] += usage.get("completion_tokens") or 0
            reasoning = details.get("reasoning_tokens")
            if isinstance(reasoning, int):
                totals["reported_reasoning_tokens"] += reasoning
                totals["reported_visible_tokens"] += (usage.get("completion_tokens") or 0) - reasoning
            else:
                totals["no_reasoning_token_breakdown"] += 1
                if tokenizer is not None:
                    reply = choice["message"]
                    reasoning_text = reply.get("reasoning_content") or reply.get("reasoning") or ""
                    totals["estimated_reasoning_tokens"] += len(tokenizer.encode(
                        reasoning_text, add_special_tokens=False).ids)
                    totals["estimated_visible_tokens"] += len(tokenizer.encode(
                        reply.get("content") or "", add_special_tokens=False).ids)
            totals["reasoning_chars"] += attempt["thinking_chars"]
    return {kind: dict(totals, median_request_seconds=median(seconds[kind]))
            for kind, totals in sorted(kinds.items())}


def ledger_checks(m2):
    units = list(m2["units"].values())
    ev = m2["evidence"]
    counts = Counter()
    counts["tool_rows"] = len(m2["presentation"])
    counts["generation_units"] = len(units)
    counts["missing_generation_extractions"] = sum(u["extraction_status"] != "received" for u in units)
    counts["invalid_unit_fields"] = sum(len(u["issues"]) for u in units)
    counts["invalid_narratives"] = sum(not u["narrative"]["valid"] for u in units)
    counts["invalid_plans"] = sum(not u["plan"]["valid"] for u in units)
    counts["plans_with_text"] = sum(bool(u["plan"]["text"] or u["plan"]["why"]) for u in units)
    counts["evidence"] = len(ev)
    counts["evidence_unlocated"] = sum(not e["valid"] for e in ev)
    counts["doc_id_repairs"] = sum(e["citation_status"] == "repaired_doc_id" for e in ev)
    counts["missing_evidence_rows"] = sum(r["evidence_status"] == "extraction_missing" for r in m2["presentation"])
    counts["no_post_generation"] = sum(r["understanding_unit"] is None for r in m2["presentation"])
    for item in ev + [j for u in units for j in u["judgments"] + u["final_judgments"]]:
        counts["need_repairs"] += len(item["normalized_needs"])
        counts["unknown_needs"] += len(item["invalid_needs"])
        if "lookup" in item:
            counts["judgments"] += 1
            counts["judgments_unlocated"] += int(not item["valid"])
            counts["source_hints_not_literal"] += int(item["source_hint"]["status"] == "not_literal")
            counts["lookup_" + item["lookup"]["status"]] += 1
    return dict(counts)


def m3_checks(root):
    out = {}
    for file in sorted(root.glob("M3/*/*/EVENTS.json")):
        result = load(file)
        audit = result["audit"]
        events = Counter()
        issues = Counter()
        for event in audit["events"]:
            events[f"{event.get('type')} {event.get('verdict')}"] += 1
        for item in audit["events"] + audit["states"]:
            issues.update(item["issues"])
        out["/".join(file.parts[-3:-1])] = {
            "event_labels": dict(events), "mechanical_issues": dict(issues), "states": len(audit["states"]),
            "format_valid": audit["schema_valid"], "lookup_reads": len(result["lookups"]["reads"]),
            "lookup_rejections": len(result["lookups"]["rejected"])}
    return out


def main(root, tokenizer_file=None):
    tokenizer = None
    if tokenizer_file:
        from tokenizers import Tokenizer
        tokenizer = Tokenizer.from_file(tokenizer_file)
    report = {"scope": load(root / "PLAN.json"), "receipt_counts": count_receipts(root, tokenizer),
              "m2": {"/".join(f.parts[-3:-1]): ledger_checks(load(f)) for f in sorted(root.glob("M2/*/*/LEDGER.json"))},
              "m3": m3_checks(root),
              "timings": {p.stem: load(p) for p in sorted(root.glob("*_TIMING.json"))}}
    status = root / "DONE.json"
    report["pipeline_status"] = load(status) if status.is_file() else {"status": "incomplete"}
    idle = root / "runtime" / "GPU_IDLE_NARR48_SERVICE.json"
    if idle.exists():
        data = load(idle)
        report["gpu"] = {"allocation": data["allocation"], "step": data["step"], "four_idle": data["four_idle"],
                         "model_stopped": data["model_stopped"], "memory_mib": [int(r[3]) for r in data["hardware"]]}
    audit = root / "QUALITY_REVIEW.md"
    report["manual_quality_review"] = audit.is_file()
    report["pilot_expansion"] = ("closed_by_critical_quality_findings" if audit.is_file()
                                 else "quality_review_pending")
    (root / "REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# Narr v4.9 运行与验收", "",
             "三条训练侧诊断轨迹各运行两遍。输入来自 v4.8 封存的整理版，保留真实查询、显示的材料和终止记录。",
             "原生 token 坐标、实际送达全文和并行子调用与返回的对应关系未验收。", "",
             "## 推理开销", "",
             "| 环节 | 请求 | 首轮有效 | 最终有效 | 重试 | 截断 | 输入 token | 输出 token | 请求中位秒 |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for k, v in report["receipt_counts"].items():
        lines.append(f"| {k} | {v['requests']} | {v['first_json']} | {v['final_json']} | "
                     f"{v['retries']} | {v['truncated']} | {v['input_tokens']} | {v['output_tokens']} | "
                     f"{v['median_request_seconds']:.2f} |")
    lines += ["", "逻辑请求数包含每个阶段的首发，输入和输出 token 合计包含重试。"
              "JSON 修复和解析失败计数见 REPORT.json。", "",
              "服务未返回思考与正文 token 分项时，用同一权重的 tokenizer 分开估计并单列。"
              "分开重分词的估计值与服务原生总量可能不同。", "",
              "## 墙钟时间", ""]
    for stage, timing in report["timings"].items():
        lines.append(f"- {stage}　{timing['wall_seconds']:.2f} 秒")
    lines += ["",
              "## M2 与 M3", "",
              "M2/、M3/ 和 REPORT.json 收录逐轨迹机械核对、原始回查和实际事件。",
              "原文匹配与格式有效率仅衡量工程核对。", ""]
    if audit.is_file():
        lines.extend(["## 原文与人工参考核对", "",
                      "质量门禁暂不通过，20 条独立验证未启动。具体差异见 [质量复核](QUALITY_REVIEW.md)。", ""])
    else:
        lines.extend(["语义质量人工复核待完成。", ""])
    if "gpu" in report:
        lines.append(f"模型服务已停止，四卡显存读数为 {report['gpu']['memory_mib']} MiB。")
    (root / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
