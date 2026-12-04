"""Aggregate cost and mechanical observations. Semantic results come from source review."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from statistics import median

from tokenizers import Tokenizer


def read(p):
    return json.loads(p.read_bytes())


def main(root, tokenizer_path):
    tok = Tokenizer.from_file(tokenizer_path)
    def tokens(text):
        return len(tok.encode(text, add_special_tokens=False).ids)

    costs, receipt_summary, response_times = defaultdict(Counter), [], defaultdict(list)
    for path in sorted(root.glob("RAW/*/*/*/*.json")):
        row = read(path)
        arm = row["arm"]
        written = path.stat().st_mtime
        response_times[arm].append((written - row["elapsed"], written))
        c = costs[arm]
        c["logical_requests"] += 1
        c[row["status"]] += 1
        c["attempts"] += len(row["attempts"])
        c["retry"] += max(0, len(row["attempts"])-1)
        output = 0
        for attempt in row["attempts"]:
            raw = attempt["response"]
            c["input_tokens"] += raw["usage"].get("prompt_tokens") or 0
            used = raw["usage"].get("completion_tokens") or 0
            c["output_tokens"] += used
            output += used
            message = raw["choices"][0]["message"]
            c["estimated_thinking_tokens"] += tokens(message.get("reasoning_content") or message.get("reasoning") or "")
            c["estimated_visible_tokens"] += tokens(message.get("content") or "")
        receipt_summary.append({k: row[k] for k in
            ("arm", "pass", "tid", "first", "last", "lane", "status", "input_tokens", "elapsed")} |
                               {"output_tokens": output, "attempts": len(row["attempts"])})
    check = {}
    for path in sorted(root.glob("OUT/*/*/*/LEDGER.json")):
        ledger = read(path)
        key = "/".join(path.parts[-4:-1])
        arm = path.parts[-4]
        view = path.with_name("CHAIN.md")
        summary = {"ledger_storage_bytes": path.stat().st_size,
                   "reading_view_tokens": tokens(view.read_text()),
                   "checks": ledger["checks"], "coverage": ledger["coverage"],
                   "reading_view_recovered": len(ledger.get("reading_view_recovered_observations", []))}
        check[key] = summary
        costs[arm]["ledger_storage_bytes"] += summary["ledger_storage_bytes"]
        costs[arm]["reading_view_tokens"] += summary["reading_view_tokens"]
    idle = root / "runtime" / "GPU_IDLE_NARR48_SERVICE.json"
    gpu = read(idle) if idle.is_file() else {}
    memory = [int(row[3]) for row in gpu.get("hardware", [])]
    status = read(root / "DONE.json") if (root / "DONE.json").is_file() else {"M2": "incomplete"}
    result = {"run": status, "costs": costs, "receipts": receipt_summary, "mechanical": check,
              "gpu_after_mib": memory, "gpu_allocation": gpu.get("allocation"),
              "max_parallel_requests": 24, "phases": {}}
    result["arm_wall_seconds_approx"] = {arm: max(t[1] for t in spans)-min(t[0] for t in spans)
                                         for arm, spans in response_times.items()}
    for phase in ("ABC", "D"):
        path = root / f"{phase}_TIMING.json"
        if path.is_file():
            result["phases"][phase] = read(path)
    (root / "REPORT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    lines = ["# 27B M2 能力诊断", "",
             "范围为三条已知诊断轨迹、每条两遍。A/B 对照同一提示词在完整轨迹和窗口输入上的表现，"
             "B/C 对照任务隔离整体效果，D 只与 C 的三个预先确定窗口配对。", "",
             "质量证据见 [能力对照](QUALITY_REVIEW.md)，既有版本核查见 [历史核查](HISTORICAL_AUDIT.md)。", "",
             "| 组 | 请求 | 尝试 | 有效 | 无回执 / 解析失败 | 截断 | 上下文不足 | 输入 token | 思考 token（估计） | 正文 token（估计） | 总输出 token | 请求中位秒 | 阅读图 token | 账本字节 |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm, cost in sorted(costs.items()):
        times = [r["elapsed"] for r in receipt_summary if r["arm"] == arm]
        types = ("logical_requests","attempts","valid","unparsed","truncated","insufficient_context","input_tokens",
                 "estimated_thinking_tokens","estimated_visible_tokens","output_tokens")
        values = [str(cost[t]) for t in types] + [f"{median(times):.2f}",str(cost["reading_view_tokens"]),
                                                str(cost["ledger_storage_bytes"])]
        lines.append("| " + " | ".join([arm]+values) + " |")
    lines += ["", "分开重分词的估计值与服务的原生总输出可能有少量差异。自然语言组保留了格式错误和截断的原始输出。"
              "本表有效栏只表示有可解析的记录。D 的阅读视图含有意留空的非配对窗口。",
              "并发上限 24。A/B/C 共用一个并发批次，单组的请求中位时间不等于该组独占运行墙钟。", ""]
    for phase, row in result["phases"].items():
        lines.append(f"- {phase} 批次墙钟 {row['wall_seconds']:.2f} 秒。")
    for arm, elapsed in sorted(result["arm_wall_seconds_approx"].items()):
        lines.append(f"- {arm} 组首发到末份回执约 {elapsed:.2f} 秒，按回执写入时间和请求耗时回推。")
    if memory:
        lines.append(f"- 推理服务退出后四卡显存 {memory} MiB，原分配保留。")
    (root / "REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
