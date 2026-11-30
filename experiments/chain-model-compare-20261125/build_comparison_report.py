"""Compile the requested private report from completed receipts."""
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chain-v133-scale-20261125"))
from build_delivery_v133 import calls, group_stats, measure, results
from publish_compare_private import allowed_files, expected_files

IDS = ("205", "18", "853", "270", "301", "183")
MODELS = {"qwen": "Qwen3.5-397B-A17B-GPTQ-Int4", "oss": "gpt-oss-120b"}
VOTES = {"Q1.2": (0.7, 2026112005), "Q1.3": (0.7, 2026112006)}


def load(path):
    return json.loads(path.read_bytes())


def interval(rows):
    times = [(datetime.fromisoformat(r["started_utc"]), r["elapsed_seconds"])
             for row in rows for _, call in calls(row) for attempt in call["attempts"]
             for r in [attempt["receipt"]]]
    return (max(start + timedelta(seconds=seconds) for start, seconds in times)
            - min(start for start, _ in times)).total_seconds()


def verify_wire(rows, model):
    for row in rows:
        for phase, call in calls(row):
            temperature, seed = VOTES.get(phase, (0, 2026112004))
            for attempt in call["attempts"]:
                request = attempt["receipt"]["request"]
                assert request["model"] == model
                assert (request["temperature"], request["seed"]) == (temperature, seed)
                assert request["max_tokens"] == 16384 and request["reasoning_effort"] == "medium"
                assert request["response_format"] == {"type": "json_object"}


def breakdown(values, title, data, seconds, note="", measured_requests=None):
    all_counts = Counter()
    values.extend(["", f"## {title}", "",
       "| 请求类型 | 已判/逻辑调用 | 重试 | 未判 | 截断/请求 | 重试后仍截断 | 输入 token/请求 | 输出 token/请求 |",
       "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for counts in data.values():
        all_counts.update(counts)
    for phase, counts in [*data.items(), ("总计", all_counts)]:
        if counts["usage"]:
            mean_in = f"{counts['input']/counts['usage']:.1f}"
            mean_out = f"{counts['output']/counts['usage']:.1f}"
        else:
            mean_in = mean_out = "—"
        truncation_rate = counts["truncated"] / counts["requests"] if counts["requests"] else 0.0
        values.append(f"| {phase} | {counts['passed']}/{counts['logical']} | {counts['retries']} | "
            f"{counts['unjudged']} | {counts['truncated']} ({truncation_rate:.2%}) | "
            f"{counts['still_truncated']} | {mean_in} | {mean_out} |")
    if measured_requests is None:
        measured_requests = all_counts["requests"]
    values.extend(["", f"{seconds:.2f} 秒，共 {measured_requests} 次请求，"
                   f"每分钟 {60*measured_requests/seconds:.1f} 次请求。{note}"])
    return all_counts


def main(work):
    root = work / "results"
    verified = load(work / "WEIGHTS_VERIFIED.json")
    metadata = load(work / "METADATA_CROSSCHECK.json")
    assert metadata["hf_revision"] == verified["hf_revision"]
    metadata_matches = sum(f["hf_status"] == "matches" for f in metadata["files"])
    restore = load(work / "restored_oss" / "RESTORE_SMOKE.json")
    assert (restore["passed"], restore["expected"]) == (4, 4)
    comparison = load(root / "COMPARE_RECEIPT.json")
    assert comparison["complete"]
    smoke = load(root / "SMOKE.json")
    assert (smoke["q2"], smoke["q4"]) == (5, 5)
    chain = load(root / "CHAIN_RECEIPT.json")
    assert chain["runs"] == 12 and chain["cases"] == list(IDS)
    frozen = work.parent / "chain-v134-scale-20261125" / "PREFLIGHT.json"
    assert chain["frozen_hashes"] == load(frozen)["hashes"]
    report = ["# Qwen3.5 与 gpt-oss 建链对照", ""]
    data = {}
    for key, label in (("qwen", "Qwen3.5"), ("oss", "gpt-oss-120b")):
        per_trace, _, all_rows = results(root / f"{key}_v134", IDS)
        assert len(all_rows) == chain["stages"] == 142
        verify_wire(all_rows, MODELS[key])
        data[key] = per_trace
        seconds = chain["seconds"] if key == "qwen" else interval(all_rows)
        remark = "" if key == "qwen" else "gpt-oss 复用 v13.4 的六条基线，当时与其余 38 条并发运行。计时从这六条最早的请求发出至最后一个响应结束。"
        breakdown(report, label, measure(all_rows), seconds, remark)
    reader = load(root / "reader_run" / "RUN_RECEIPT.json")
    reader_counts = {key: Counter(logical=r["cases"], passed=r["passed"], retries=r["retries"],
          unjudged=r["unjudged"], truncated=r["truncated"], still_truncated=r["terminal_truncated"],
          input=r["input_tokens"], output=r["output_tokens"], usage=r["usage"], requests=r["requests"])
          for key, r in reader["stats"].items()}
    reader_note = (f"计时和吞吐取续接窗口。汇总覆盖两段回执，续接复用 {reader['reused_cases']} 个已完成样本。"
                   if reader.get("seconds_scope") else "")
    breakdown(report, "Qwen3.5 读链", reader_counts, reader["seconds"], reader_note, reader.get("new_requests"))
    report.extend(["", "| 模型 | 两遍档位一致 | 两遍答案一致 |", "|---|---:|---:|"])
    for key in ("qwen", "oss"):
        summary = group_stats(data[key], IDS)
        report.append(f"| {key} | {summary['tier']}/{summary['steps']} | {summary['answer']}/{summary['steps']} |")
    report.extend(["", "| 轨迹 | Qwen a 遍证据数 | gpt-oss a 遍证据数 | Qwen 链 | gpt-oss 链 |",
                   "|---|---:|---:|---|---|"])
    for q in IDS:
        tid = f"{q}__rep1"
        def links(key):
            return " · ".join(f"[{v}](results/{key}_v134/CHAIN/{tid}/{v}.md)" for v in ("a","b"))
        report.append(f"| {tid} | {data['qwen'][q]['evidence_a']} | {data['oss'][q]['evidence_a']} | {links('qwen')} | {links('oss')} |")
    report.extend(["", "[Qwen STATE](results/qwen_v134/STATE/) · [Qwen CONFIDENCE](results/qwen_v134/CONFIDENCE/) · "
                   "[gpt-oss STATE](results/oss_v134/STATE/) · [gpt-oss CONFIDENCE](results/oss_v134/CONFIDENCE/)", "",
                   " · ".join(f"[{mode}_{v}](results/reader_qwen/{mode}_{v}.jsonl)" for mode in ("R_stage","R_whole") for v in ("a","b")), ""])
    (work / "REPORT.md").write_text("\n".join(report), encoding="utf-8", newline="\n")
    svc = load(root / "SERVICE_RECEIPT.json")
    gpu_rows = [line.split(",") for line in (root / "qwen_gpu.csv").read_text().splitlines() if line.count(",")==3]
    memory = {}
    for card, name, total, used in gpu_rows:
        try:
            memory[card] = (name.strip(), int(total), max(int(used), memory.get(card, ("",0,0))[2]))
        except ValueError:
            continue
    model = ["# Judge 部署记录", "", f"- 仓库 `{verified['repo']}`，ModelScope revision `{verified['revision']}`。",
             f"- {len(verified['files'])} 个文件共 {verified['bytes']:,} 字节，全部通过官方清单 SHA-256。",
             f"- Hugging Face revision `{verified['hf_revision']}`，分片与 Qwen 官方 ModelScope 清单一致 {verified['huggingface_shard_hashes_matched']}/{verified['huggingface_shard_hashes_required']}。",
             f"- 其余文件有 {metadata_matches}/{len(metadata['files'])} 与 Hugging Face 一致。差异限于仓库元数据 `.gitattributes` 和 ModelScope 专用的 `.mv`。",
             "- 权重盘预检剩余约 7.05 TiB。",
             f"- vLLM {svc['vllm']}，Q2 冒烟 {smoke['q2']}/5，Q4 冒烟 {smoke['q4']}/5。",
             f"- gpt-oss 四个 TP1 副本恢复后，实际生成请求通过 {restore['passed']}/{restore['expected']}。", "",
             "| GPU | 型号 | 总量 MiB | 采样峰值 MiB |", "|---|---|---:|---:|"]
    for card, (name, total, peak) in sorted(memory.items()):
        model.append(f"| {card} | {name} | {total} | {peak} |")
    model.extend(["", "## 生成配置", "",
                  "| 调用 | temperature | seed |", "|---|---:|---:|",
                  "| Q1 第 1 票、Q2–Q5、R_stage、R_whole | 0 | 2026112004 |",
                  "| Q1 第 2 票 | 0.7 | 2026112005 |",
                  "| Q1 第 3 票 | 0.7 | 2026112006 |", "",
                  "- 各请求均使用 `max_tokens=16384`、`response_format=json_object`，并发送 "
                  "`reasoning_effort=medium`。Qwen 模板默认开启思考，冒烟回执有思考输出。",
                  "- `trust_remote_code=False`。截断按相同请求重试一次，仍截断记为未判。",
                  "", "```sh", (root / "launch.txt").read_text().strip(), "```", ""])
    (work / "MODEL.md").write_text("\n".join(model), encoding="utf-8", newline="\n")
    delivery = work / "delivery"
    for name in expected_files():
        source = root / name if name == "OSS_PROVENANCE.json" else work / name
        target = delivery / name
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(source, target)
    manifest = {name: sha256(data).hexdigest() for name, data in allowed_files(delivery).items()}
    (work / "DELIVERY_SHA256.json").write_text(json.dumps(manifest) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

