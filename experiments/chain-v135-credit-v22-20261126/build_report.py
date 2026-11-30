"""Build the final report after verifying both optimizer receipts and both refs."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPO = Path(sys.argv[1])
JOB = sys.argv[2]
BASE = "7481d78d114e62a4032ebbc02ffd64cad4f7b70b"
START = datetime(2026, 11, 26, 15, 1, 59, tzinfo=timezone.utc)


def read(path):
    return json.loads(path.read_bytes())


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def results():
    statuses = [line.split("|") for line in (RESULTS / "slurm.psv").read_text(encoding="utf-8").splitlines()]
    mode_results = []
    for index, preset in enumerate(("C_W", "C_W_v211")):
        receipt = read(RESULTS / f"{preset}_result.json")
        manifest = read(RESULTS / f"{preset}_smoke_manifest.json")
        row = next(row for row in statuses if row[0] == f"{JOB}_{index}")
        assert row[2] == "COMPLETED" and row[4] == "0:0" and "gres/gpu" not in row[5]
        assert receipt["preset"] == manifest["preset"] == preset
        assert receipt["job_id"] == manifest["job_id"] == JOB
        assert receipt["array_task"] == str(index) and receipt["state"] == "completed"
        assert receipt["optimizer_steps"] == 1 and receipt["all_finite"]
        assert math.isfinite(receipt["loss"]) and math.isfinite(receipt["gradient_norm"])
        assert receipt["gpus"] == receipt["online_judge_calls"] == 0
        assert receipt["generated_tokens"] == 140454 and receipt["native_spans"] == 49
        assert receipt["ledger_fallback_groups"] == 1 and receipt["ledger_fallback_trajectories"] == 2
        assert manifest["source_trajectories"] == 44 and manifest["batch_trajectories"] == 46
        assert manifest["source_exec_records"] == 519 and manifest["source_executions"] == 645
        assert manifest["old_prob_cache_read_only"] and not manifest["pretrained_weights_loaded"]
        mode_results.append((receipt, manifest))
    return mode_results


public_hash = git("rev-parse", "HEAD")
assert git("rev-parse", "origin/feat/credit-v21") == public_hash
assert git("branch", "--show-current") == "feat/credit-v21"
scope = git("diff", "--name-only", BASE, public_hash).splitlines()
scan = read(RESULTS / "additional_scan.json")
assert scan["passed"] and scope == scan["public_files"]
assert not scan["prompt_or_secret_findings"]
parity = read(RESULTS / "PARITY.json")
assert all(not parity[key]["mismatches"] for key in (
    "ledger", "per_trajectory", "pseudo_groups", "legacy_credit", "recorded_provider"))
assert parity["ledger"]["chains"] == 88 and parity["pseudo_groups"]["groups"] == 6
assert parity["reference_test"]["stdout_lines_equal"]
assert len(read(RESULTS / "reference_hashes.json")) == 23
smoke = results()
binding = dict(public_commit=public_hash, base_commit=BASE, changed_files=scope, slurm_job=JOB,
               cancelled_pre_review_job="201544", archive_sha256=sha(ROOT / "source_v22.tar.gz"),
               paired_ledgers_sha256=sha(RESULTS / "paired_ledgers.internal.json"),
               changed_runtime_files_bound_to_archive=scan["cpu_pack_matches_changed_source_files"],
               runtime_judge_requests=0, gpus=0)
inputs = dict(line.split(maxsplit=1) for line in (ROOT / "SMOKE_SHA256SUMS").read_text(
    encoding="utf-8").splitlines())
assert inputs[binding["archive_sha256"]].strip() == "source_v22.tar.gz"
assert inputs[binding["paired_ledgers_sha256"]].strip() == "paired_ledgers.internal.json"
(RESULTS / "code_binding.json").write_text(json.dumps(binding, indent=2) + "\n", encoding="utf-8")
if "--bind-only" in sys.argv:
    print(json.dumps({"verified_job": JOB, "smoke": [row[0] for row in smoke]}, ensure_ascii=False))
    raise SystemExit(0)

private = read(ROOT / "RESULT_COMMIT.json")
assert private["repo"] == "slyfeness/ledgercredit-private-review" and private["verified"]
assert private["branch"] == "impl/credit-v22-20261126"
tests = {row["suite"]: row for row in read(RESULTS / "test_runs.json")["runs"]}
assert all(row["exit_code"] == 0 for row in tests.values())
synthetic = tests["credit_synthetic"]
elapsed = round((datetime.now(timezone.utc) - START).total_seconds() / 60)
report = [
    "# 建链 v13.5 与信用分配 v2.2 接入验收", "",
    f"- 公开分支 `feat/credit-v21`，提交 `{public_hash}`。",
    f"- 私有分支 `impl/credit-v22-20261126`，提交 `{private['commit']}`。",
    f"- 从首个测试文件创建到交付约 {elapsed} 分钟。真实 Judge 调用 0 次，GPU 分配 0 张。",
    "- 公开变更共 14 个文件。冻结参考文件的 23 项 SHA-256 核验通过。公开内容扫描无泄漏，"
    "短内容扫描的 2 个候选均为既有 SHA-256 字面值碰撞。", "",
    *[f"- `{name}`" for name in scope], "",
    "## 合成测试与一致性", "",
    f"- 信用合成测试 {synthetic['passed']}/{synthetic['passed'] + synthetic['skipped'] + synthetic['failed']}。"
    "包含从参考移植的 5 项与 Q3 消融等价测试 1 项。", "",
    "| 一致性验证 | 结果 |", "|---|---|",
    "| 1. 账本 | 88 遍的 derived 与 uptake 逐字段相同，录制 provider 的 44 组双遍也一致 |",
    "| 2. 信用 | 44 条 × 2 配置及 6 个伪组，浮点最大绝对差 0，字符串完全一致 |",
    "| 3. v2.1.1 回归 | 三个开关全关并使用 v13.4 derived 时，逐字段完全一致 |",
    "| 4. 参考测试 | 装入训练模块后，5 行输出逐行相同 |", "",
    "## 全量回归", "",
]
for suite, display in (("ledger_grpo", "Ledger-GRPO"), ("phase1", "Phase1"), ("credit_synthetic", "信用")):
    row = tests[suite]
    report.append(f"- {display} {row['passed']} 通过，{row['failed']} 失败，{row['skipped']} 跳过。")
report += [
    "", "## CPU 冒烟", "",
    f"Slurm `{JOB}_0` 与 `{JOB}_1` 均正常退出。每个预设输入 44 条冻结轨迹及一个附加"
    "空账本组，覆盖 46 条、7 组、49 个原生序列段和 140,454 个生成 token，各执行 1 个优化步。"
    "模型为随机初始化的 CPU 小模型，沿用前一轮缓存的初始策略概率。",
    "", "| 预设 | Loss | 梯度范数 | 有限 | 回退组/轨迹 | 错误路线单元各类 | 保留 E_route | 门控丢弃各类 | 未接住事实 | 秒 |",
    "|---|---:|---:|---|---:|---|---:|---|---:|---:|",
]
for row, _ in smoke:
    labels = row["route_label_units"]
    routes = " / ".join(str(labels.get(label, 0)) for label in ("知错不改", "坚持无据候选", "沿限定走"))
    dropped = ", ".join(f"{name} {count}" for name, count in sorted(row["gate_dropped"].items())) or "0"
    report.append(f"| {row['preset']} | {row['loss']:.10f} | {row['gradient_norm']:.10f} | 是 | "
                  f"{row['ledger_fallback_groups']}/{row['ledger_fallback_trajectories']} | {routes} | "
                  f"{row['gated_route_events']} | {dropped} | {row['not_taken_up']} | {row['seconds']:.1f} |")
report += [
    "", "错误路线列依次为知错不改、坚持无据候选、沿限定走。同一步可有多个标签，计分时最多收一份。",
    "", "## 发现的问题", "",
    "- 代码复查发现空账本整组回退、a/b 回放回执和预生成账本版本的接入边界。修正并加入回归后，"
    "旧 CPU 作业 201544 在优化前取消，最终两步均绑定修正后的源码。",
    "- 标准录制格式携带账本版本特征。省略这些字段的自定义 provider 仍需保证所供账本与预设匹配。",
    "- 参考实现的接住依赖字面匹配。真实历史轨迹缺少原采样 logprob，CPU 冒烟仅验收接入、数值和回退。",
]
(ROOT / "REPORT.md").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"report": "REPORT.md", "elapsed_minutes": elapsed, "public_commit": public_hash,
                  "private_commit": private["commit"]}))
