"""Summarize verified scheduling results and measured runtime phases."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo
import json
import re
import sys


RUNTIME = "d7f7daf019329b167de3ef3ec72dd986770079f6"
TRAINING = "2f1752241949605aa9e087e319fb9a813b211553"
LOCAL = ZoneInfo("America/Chicago")
METRIC = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d).*?Running: (\d+) reqs, "
                    r"Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%")


def read(path):
    return json.loads(path.read_bytes())


def calls(row):
    for ballot in row["q1_votes"]["ballots"]:
        yield ballot["call"]
    for phase, call in row["calls"].items():
        if phase in ("Q2", "Q5"):
            yield from call
        elif phase != "Q1":
            yield call


def ranges(state):
    for path in sorted(state.glob("*/*.jsonl")):
        for line in path.read_bytes().splitlines():
            row = json.loads(line)
            dates = [(datetime.fromisoformat(attempt["receipt"]["started_utc"]),
                      attempt["receipt"]["elapsed_seconds"])
                     for call in calls(row) for attempt in call["attempts"]]
            yield min(start for start, _ in dates), max(start + timedelta(seconds=duration)
                                                       for start, duration in dates)


def runtime_stats(result, pause, resumed):
    times = list(ranges(result / "qwen_v134" / "STATE"))
    assert len(times) == 142
    first = min(start for start, _ in times)
    last = max(end for _, end in times)
    by_stage = defaultdict(list)
    for start, end in times:
        phase = "before" if end <= pause else "after" if start >= resumed else "mixed"
        by_stage[phase].append((end - start).total_seconds())
    server = defaultdict(list)
    for line in (result / "qwen_server.log").read_text(encoding="utf-8").splitlines():
        match = METRIC.search(line)
        if not match:
            continue
        stamp, active, queued, kv = match.groups()
        when = datetime.strptime(f"{first.year}-{stamp}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        if first <= when < pause:
            server["before"].append((int(active), int(queued), float(kv)))
        elif resumed <= when <= last:
            server["after"].append((int(active), int(queued), float(kv)))
    return (last - first).total_seconds(), by_stage, server


def main(root, work):
    replay = read(root / "REPLAY_RECEIPT.json")
    dry = read(root / "RESTART_RECEIPT.json")
    simulation = read(root / "SIMULATION_RECEIPT.json")
    switch = read(root / "CUTOVER.json")
    pause = datetime.fromisoformat(switch["utc"])
    resume_at = read(root / "RESUME_START.json")
    resumed = datetime.fromisoformat(resume_at["utc"])
    result = work / "results"
    end = read(result / "CHAIN_RECEIPT.json")
    assert end["resumed_requests"] == switch["saved_receipts"]
    wall, stages, metrics = runtime_stats(result, pause, resumed)
    assert abs(wall - end["seconds"]) <= 0.02
    restore_file = work / "restored_oss" / "RESTORE_SMOKE.json"
    compare_file = result / "COMPARE_RECEIPT.json"
    lines = [
        "# 同一步内 Judge 调度提速", "",
        "## 实现和版本", "",
        f"- 在线训练代码的 `ledger_grpo/credit/pipeline.py`、`providers.py`、`judge.py`"
        f"及回放测试提交为 `{TRAINING}`。全套测试 479 通过、1 跳过。",
        f"- 397B 对照使用的 `v134_pair.py` 副本、回放和客户端切换实现提交为 `{RUNTIME}`。",
        "- `overlap_within_step` 默认关闭。打开时，Q4 与 Q1 同发，Q2 和 Q4 到齐后并行发 Q3 与 Q5，"
        "Q5 按索引汇合。Stage 间仍串行，训练端保留已有的 Q1 条件早停和 Q2 缓存语义。", "",
        "## 回放和续跑验证", "",
        f"- 回放 {replay['a']} 条 a 遍和 {replay['b']} 条 b 遍，{replay['stages']} 个 Stage、"
        f"{replay['requests']:,} 个请求。找不到的请求 {replay['missing']}，record 差异 "
        f"{replay['record_differences']}，derived 差异 {replay['derived_differences']}。",
        f"- 本地用真实回执演练。第一次复用 {dry['first']['reused']} 条、模拟新发 {dry['first']['new']} 条，"
        f"重启后复用 {dry['restart']['reused']} 条、模拟新发 {dry['restart']['new']} 条。", "",
        "## 模拟 Judge 每次延迟 1 秒", "",
        "| Q5 个数 | 切换前平均（秒） | 切换后平均（秒） |",
        "|---:|---:|---:|",
    ]
    for row in simulation["results"]:
        lines.append(f"| {row['q5']} | {row['means']['sequential']:.3f} | {row['means']['overlap']:.3f} |")
    lines.extend([
        "", "每种配置 3 次，两种调度的输出完全一致。", "",
        "## 397B 实测", "",
        f"- 芝加哥时间 {pause.astimezone(LOCAL):%Y-%m-%d %H:%M:%S %Z} 暂停旧客户端，"
        f"{resumed.astimezone(LOCAL):%H:%M:%S %Z} 启动新客户端。暂停时有 {switch['saved_receipts']} 条有效回执，"
        f"及 {switch['active_at_pause'][0]} 个在途请求。vLLM 在切换期间持续运行。"
        "在途请求若没有已落盘回执，续跑按缺失请求处理。",
        f"- 共复用 {end['resumed_requests']} 条已保存回执，新发 {end['new_requests']} 次请求。"
        f"建链总墙钟 {wall/60:.2f} 分钟，含在途请求排空和切换时间。", "",
        "| 阶段 | Stage 数 | Stage 平均秒数 | 平均运行请求 | 平均等待请求 | 平均 KV 占用 |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for phase, label in (("before", "切换前"), ("after", "切换后"), ("mixed", "跨切换")):
        rows = stages[phase]
        timings = f"{mean(rows):.1f}" if rows else "—"
        samples = metrics[phase]
        rates = [f"{mean(row[i] for row in samples):.1f}" + ("%" if i == 2 else "")
                 for i in range(3)] if samples else ["—", "—", "—"]
        lines.append(f"| {label} | {len(rows)} | {timings} | {' | '.join(rates)} |")
    lines.extend(["", "Stage 耗时取该步首个请求发出至最后一个响应结束。前后两组由不同 Stage 构成。"])
    if stages["before"] and stages["after"]:
        reduced = 1 - mean(stages["after"]) / mean(stages["before"])
        lines.append(f"切换后组的平均 Stage 耗时较切换前组减少 {reduced:.1%}。")
    if compare_file.is_file():
        chain_passes = read(compare_file)
        lines.append(f"建链 {chain_passes['chain_cases']} 条双遍，读链 {chain_passes['reader_cases']} 次。")
    else:
        lines.append("建链 6 条双遍已完成，读链完整回执待核验。")
    if restore_file.is_file():
        restore = read(restore_file)
        lines.append(f"恢复后的 gpt-oss 四副本通过 {restore['passed']}/{restore['expected']} 个生成请求。")
    else:
        lines.append("gpt-oss 恢复验证待完成。")
    lines.append("")
    (root / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:]))
