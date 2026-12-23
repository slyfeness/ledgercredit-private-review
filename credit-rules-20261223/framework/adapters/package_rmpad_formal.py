"""Package the formal RMPAD benchmark and preserve incomplete phase receipts."""
from collections import defaultdict
import csv
from datetime import datetime, timezone
import json
import re
from pathlib import Path
import shutil

root = Path.cwd()
out = root / "delivery/SPEED_V2/RMPAD_NOW/FORMAL"
out.mkdir(parents=True, exist_ok=True)
source = root / "cases/fast/rmpad-now"
methods = ("CW-GRPO-base-4B", "GiGPO-4B", "CW-GRPO-base-9B", "GiGPO-9B")
default = {"CW-GRPO-base-4B": (509.60306657105684, 690.157),
           "CW-GRPO-base-9B": (702.801, 745.753),
           "GiGPO-4B": (1477.458, None), "GiGPO-9B": (None, None)}
result = json.loads((root/"logs/RMPAD_FORMAL_EXIT.json").read_text())
closed = root/"logs/gpu-idle-rmpad-now-final.json"
assert closed.exists(), "GPU release receipt missing"
result["gpu_idle_mib"] = json.loads(closed.read_text())
jobs = (root/"logs/RMPAD_FORMAL_FINAL_STEPS.txt").read_text()
result["active_job_steps_at_packaging"] = jobs.splitlines()
result["cases"] = {}
comparisons, details, attempts = [], [], []

def read(path):
    return json.loads(path.read_text()) if path.exists() else None

def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def copy(path, dest):
    if path.is_file():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest/path.name)

def number(val, digits=2):
    return "—" if val is None else f"{val:.{digits}f}"

def table(columns, rows):
    line = lambda cells: "| " + " | ".join(map(str, cells)) + " |"
    return "\n".join([line(columns),line(["---"]*len(columns)),*(line(r) for r in rows)])

for method in methods:
    result["cases"][method] = {}
    last = None
    for case in sorted((source/method).glob("attempt-*")):
        last = case
        step_status = read(case/"STATUS.json")
        failure = []
        raw = case/"train.raw"
        if raw.is_file() and (step_status or {}).get("status") != "completed":
            pattern = re.compile(r"GO2_NUMERIC_STOP|OutOfMemoryError|CUDA out of memory|(?:AssertionError|RuntimeError|ValueError|TypeError|KeyError|FloatingPointError|ModuleNotFoundError|AttributeError): |srun: error", re.I)
            for line in raw.open(errors="replace"):
                line = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", line).strip()
                if pattern.search(line):
                    failure.append(line)
            failure = list(dict.fromkeys(failure[-40:]))
        phase = {x["step"]:x for x in lines(case/"metrics.jsonl")}
        receipts = {x["step"]:x for x in lines(case/"rollout-receipts.jsonl")}
        phase_timings = {x["step"]:x["timings"] for x in lines(case/"phase-receipts.jsonl")}
        cancel = read(case/"CANCEL_REASON.json")
        adapter = (case/"THINK_BOUNDARY_SOURCE.sha256").exists()
        telemetry = read(case/"TELEMETRY_RETRY.json")
        pre_update = {x["step"]:x for x in lines(case/"delta-pre-update.jsonl")}
        for step in (1,2):
            item = read(case/f"delta-{step}.json")
            if item:
                pre_update[step] = item
        probes, peak, gpu_samples = defaultdict(list), {}, []
        for item in sorted(case.glob("prompt-logits-rank-*.jsonl")):
            for row in lines(item):
                probes[row["step"]].append(row)
        gpu = case/"gpu.csv"
        if gpu.is_file():
            for row in csv.reader(gpu.open()):
                if len(row)==3 and row[1].strip().isdigit() and row[2].strip().isdigit():
                    idx, usage = int(row[1]), int(row[2])
                    peak[idx] = max(peak.get(idx, 0), usage)
                    epoch = datetime.strptime(row[0].strip(), '%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp()
                    gpu_samples.append((epoch, idx, usage))
        dest = out/"RUNS"/method/case.name
        for filename in ("LAUNCH.json","RESOLVED_CONFIG.yaml","STATUS.json","START","STEP","RETRIEVAL_DEVICE.txt",
                         "rollout-receipts.jsonl","metrics.jsonl","delta-1.json","delta-2.json","delta-pre-update.jsonl","gpu.csv",
                         "phase-receipts.jsonl","GI_NUMERIC_FAILURE.jsonl","CW_BACKWARD_OOM.jsonl","CANCEL_REASON.json","TELEMETRY_RETRY.json","THINK_BOUNDARY_SOURCE.sha256"):
            copy(case/filename,dest)
        for pattern in ("prompt-logits-rank-*.jsonl","sync-*.jsonl"):
            for filename in sorted(case.glob(pattern)):
                copy(filename,dest)
        steps={}
        for step in sorted(set(phase)|set(receipts)|set(pre_update)|set(probes)):
            metrics = phase.get(step, {})
            receipt = receipts.get(step,{})
            timing = metrics.get("timings") or phase_timings.get(step,{})
            delta = metrics.get("logprob") or pre_update.get(step)
            prompt = probes.get(step,[])
            seconds = max((r["seconds"] for r in prompt), default=None)
            old = timing.get("old_log_prob")
            elapsed = timing.get("step")
            step_peak = {}
            end = metrics.get("epoch")
            if end is not None and elapsed is not None:
                for epoch, idx, usage in gpu_samples:
                    if end-elapsed <= epoch <= end:
                        step_peak[idx] = max(step_peak.get(idx, 0), usage)
            steps[step] = dict(timings_raw=timing, rollout_wall=timing.get("gen",receipt.get("rollout_wall_s")),
                old_adjusted=old-(seconds or 0) if old is not None else None,
                step_adjusted=elapsed-(seconds or 0) if elapsed is not None else None,
                prompt_probe_wall=seconds, prompt_logit_max=max((r["max_abs_logit_delta"] for r in prompt),default=None),
                prompt_probe_rank_count=len(prompt), grad_norm=metrics.get("grad_norm"),
                logprob=delta, rollout_receipt=receipt, metrics=metrics, gpu_peak_mib=step_peak)
            delta = delta or {}
            details.append([method,case.name,step,number(steps[step]["rollout_wall"]),number(old),
                number(timing.get("ref",timing.get("ref_log_prob"))),number(timing.get("update_actor")),number(elapsed),
                number(steps[step]["step_adjusted"]),receipt.get("position",{}).get("misaligned_tokens","—"),
                f'{receipt["matched_ids"]}/{receipt["native_ids"]}' if receipt else "—",
                "/".join(number(delta.get(key),5) for key in ("mean","p95","max")),
                number(seconds),
                " / ".join(str(step_peak.get(card,"—")) for card in (1,2,3,7))])
        result["cases"][method][case.name]=dict(status=step_status,steps=steps,gpu_peak_mib=peak,failure_log_lines=failure,
            cancel_reason=cancel,telemetry_recovery=telemetry,thinking_boundary_adapter_applied=adapter)
        attempts.append([method,case.name,(step_status or {}).get("step","—"),(step_status or {}).get("status","—"),
            (case/"RETRIEVAL_DEVICE.txt").read_text().strip() if (case/"RETRIEVAL_DEVICE.txt").is_file() else "—",
            " / ".join(str(peak.get(card,"—")) for card in (1,2,3,7))])
    entry = result["cases"][method].get(last.name,{}) if last else {}
    step2 = entry.get("steps",{}).get(2,{})
    status = (entry.get("status") or {}).get("status","未启动")
    step2_old = step2.get("old_adjusted")
    speed_old = default[method][1]/step2_old if step2_old and default[method][1] and not entry.get("thinking_boundary_adapter_applied") else None
    comparisons.append([method,status,number(default[method][0]),number(default[method][1]),
        number(step2.get("rollout_wall")),number(step2_old),number(step2.get("step_adjusted")),
        number(speed_old), "—"])

for name in ("rmpad_measure.py","rmpad_telemetry.py","rmpad_prompt_logits.py","rmpad_pass_gate.py","package_rmpad_formal.py","rmpad_retry_cpu_outage.py","go2_thinking_boundary.py"):
    copy(root/"code"/name,out/"CODE")
for name in ("FAST_RUNTIME.patch","RMPAD_ONLY.patch","RMPAD_TELEMETRY.patch","RMPAD_PASS.md","RMPAD_PASS_SUPPLEMENT.md","HASHES.md","GI_THINK_PROJECTION.patch","CW_THINK_PROJECTION.patch"):
    copy(root/"proof"/name,out/"PROOF")
copy(root/"proof/RMPAD_END_ALGORITHM_CHECK.txt",out/"PROOF")
for name in ("31a3512e.sha256","search.sha256"):
    copy(root/"proof/ENV"/name,out/"PROOF/ENV")
for name in ("rmpad-formal-controller.raw","gpu-idle-rmpad-now-final.json","RMPAD_FORMAL_EXIT.json","RMPAD_FORMAL_FINAL_STEPS.txt","RMPAD_FORMAL_INTERRUPTED_CPU_FLAT.json","RMPAD_FORMAL_CW4B_EXHAUSTED.json"):
    copy(root/"logs"/name,out/"LOGS")
(out/"METRICS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
completed=sum(row[1]=="completed" for row in comparisons)
conclusion=f"去空白正式测速完成 {completed}/4 组。"
if completed < 4:
    conclusion += "停止原因见下文。"
report = ["# RMPAD 正式测速", "", conclusion, "", f"终态为 `{result['reason']}`。已按停止条件保留现有回执。", "",
    "表中的 CW-GRPO-base 是用 CW 框架运行的普通 GRPO。带 Judge 的 CW-GRPO 在 FAST_FINAL 单测。", "",
    "## 第 2 步与默认配置对照","",
    table(["配置","终态","默认采样秒","默认旧策略回执间隔秒","去空白采样秒","去空白旧策略秒","去空白整步秒",
           "旧策略粗略倍数","整步提速倍数"],comparisons),"",
    "默认配置没有一步完整更新，整步提速没有可用分母。旧策略默认值是两条回执的间隔，包含核验开销，且默认只有第 1 步，所以表中倍数为粗略估算。GiGPO 未完成默认旧策略重算。STANDING_FIX 修正前后的 rollout 可能截然不同，解析存在变更的组只并列原始耗时。首组 GPU Flat 在反向申请 13.04–13.96 GiB 时 OOM。切 CPU Flat 后 688 次已记录的检索超时令第二次结果不可作测速，已只停止该步。第三次恢复 GPU Flat 并缩小 log-softmax 分块，使用修正后的动作入口。512 行块的反传申请 20.30 GiB 时该卡可用 5.03 GiB。256 行块的反传仍申请 14.47–16.78 GiB。最后两次的旧策略检查 A 均通过，旧策略用时 101.36 和 83.41 秒，未完成整步。",
    "", "CW 4B 的栈停在 actor loss.backward。输入为已去空白的有效序列。20.30 GiB 与约 43.9k 行 × 248,320 词表 × BF16 的整块张量相符，也接近日志观察到的长序列长度。现有回执没有精确到失败梯度算子和轨迹，不能确认就是 lm_head 梯度。当前分块发生在完整 lm_head 投影之后，继续只缩小 softmax 行块无法排除反传为全词表张量分配一次大内存。CW 9B 第一尝试的 rank 3 / 批内第 112 行记录显示，19,349 个有效 token 中原 prompt 832、生成 10,131、工具及边界 8,386。该长度的 BF16 词表矩阵为 8.9495 GiB，反传申请为 8.95 GiB，卡上只剩 5.55 GiB。另有 rank 0 第 16 行含 19,835 个有效 token。CW 9B 第三次的 rank 0 第 16 行有 25,826 个有效 token，对应完整投影约 11.95 GiB。第四次同一批内行有 19,474 个有效 token，对应约 9.01 GiB。两次分别在该量级的反传分配处 OOM。以上是长样本落到词表级反传的显存峰值，检查 A 均在阈值内。建议下一轮单独验证分块词表投影能否保留原 loss 口径，同时降低反传峰值。", "", "## 每步数据", "",
    table(["配置","尝试","步","采样秒","旧策略原始秒","参考秒","更新秒","整步原始秒","整步扣探针秒",
           "位置错位","生成 ID 匹配","Δlogp 均值/P95/最大","已启动探针秒","卡 1 / 2 / 3 / 7 峰值 MiB"], details),
    "", "FAST_FINAL 下达时首组已经启动。已有探针的最慢 rank 耗时从旧策略和整步计时中单列扣除，原始计时仍留存。后续新启动的组取消 prompt 探针。",
    "", "## 作业与显存", "",
    table(["配置","尝试","训练作业步","状态","Flat 检索","卡 1 / 2 / 3 / 7 峰值 MiB"],attempts),
    "", f"清理后的作业为 `{result['job']}`。卡 1、2、3、7 显存分别为 " +
       "、".join(str(result["gpu_idle_mib"][str(i)]) for i in (1,2,3,7))+" MiB。常驻 Judge 保持关闭。",
    "", "GiGPO 4B 首次实跑在首步更新调用返回后，统计层因 nonzero_rewards 为 NumPy int64 而无法写 JSON。位置错位为 0，1,000,677 个生成 ID 全部匹配，Δlogp 为 0.01264 / 0.07827，旧策略重算用时 107.00 秒。将计数转为原生 int 后通过 CPU 复现，再按原 GPU Flat 配置重跑。第一次更新后的精确整步耗时缺失。GiGPO 9B 的首次尝试完成首步更新，整步 1,396.00 秒，229,174 个生成 ID 全部匹配，位置错位为 0，Δlogp 为 0.01322 / 0.08112。第二步在 vLLM 唤醒 KV 缓存时 OOM。调用栈停在 CUDA cuMem 映射，卡 3 在错误前采样到 81,110 MiB，此时上一轮的优化器状态已建立。错误行未记录单次申请量。切 CPU Flat 的第二次尝试在采样阶段形成 78 条检索超时。首批 32 个查询耗时 66.005 秒，超过原生 60 秒读超时，已停止对应作业步。恢复 GPU Flat 并将 log-softmax 降至 512 行后，第三次首步完成，整步 1,463.86 秒，230,236 个生成 ID 全部匹配，位置错位为 0，Δlogp 均值 / P95 为 0.01322 / 0.08127。第二步在同一个 CUDA cuMem 映射调用再次 OOM。第四次把分块降至 256 行，完成 1,666.92 秒的首步更新，253,554 个生成 ID 全部匹配，位置错位为 0，Δlogp 均值 / P95 为 0.01320 / 0.08095，随后在同一调用第三次 OOM。继续缩小训练侧分块没有排除第二步 KV 恢复的压力。FAST_FINAL 可在其采样显存项调整 vLLM 的缓存预算。CPU Flat 的检索超时另行记录。故障行、停止原因及各步未完成阶段保存在 [METRICS.json](METRICS.json)。",
    "", "## 用户给出的放行理由（原文）", "", (root/"proof/RMPAD_PASS.md").read_text().rstrip(),
    "", "## 用户补充（原文）","",(root/"proof/RMPAD_PASS_SUPPLEMENT.md").read_text().rstrip(),"",
    "诊断的 logits 与 loss 在各自复测中逐位相同。按原始 JSON 记录，梯度范数同路径的复测相对差为带填充 0.000133、去空白 0.000448。",
    "", "历史记录见 [默认配置原始读数](../DEFAULT.json)、[首次验收](../REPORT.md) 和 [短序列诊断](../DIAG/REPORT.md)。每步以位置、采样 ID 和旧策略 Δlogp 作验收。18 项算法 SHA-256 复核见 [HASHES.md](PROOF/HASHES.md)。",
    "", "逐步完整浮点值和作业终态见 [METRICS.json](METRICS.json)。", ""]
(out/"REPORT.md").write_text("\n".join(report))
print(out)
