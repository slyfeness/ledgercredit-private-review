"""Replay the SAGE pipeline, then verify the bounded data-only exports."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from collect_sage import (KINDS, SAMPLE, assert_input, attempt_error, load_material, needs_retry,
                          request_wire, tally, usable_conditions)
import ledger_v162 as ledger
from v14_runner import dump, read, save, write


ROOT = Path(__file__).resolve().parent
OUT, FOUND = ROOT / "results_sage", ROOT / "found"
summary = read(ROOT / "SUMMARY.json")
inputs, prompts = load_material(ROOT / "INPUTS_SAGE_v16.internal.json", ROOT / "reference")
counts, failures = {kind: Counter() for kind in KINDS}, Counter()
files, skipped = set(), []


def data(path, *, lines=False):
    files.add(path)
    return [json.loads(line) for line in path.read_bytes().splitlines()] if lines else read(path)


def verify_call(kind, body, row):
    assert_input(kind, body)
    wire = request_wire(prompts[kind], body)
    assert row["kind"] == kind and row["user_content"] == wire["messages"][1]["content"]
    receipts = row["receipts"]
    assert len(receipts) == 1 + needs_retry(kind, receipts[0])
    assert row["retried"] is (len(receipts) == 2)
    assert all(r["request"] == wire and r["elapsed_seconds"] >= 0 and "output_tokens" in r for r in receipts)
    last = receipts[-1]
    error = attempt_error(kind, last)
    assert row["error"] == error and row["passed"] is (error is None)
    assert row["parsed_success"] is isinstance(last["parsed"], dict) and row["raw_output"] == last["raw_response"]
    assert row["parsed"] == (last["parsed"] if error is None else None)
    if error:
        failures[kind + " " + error] += 1
    tally(counts[kind], row)
    return row["parsed"]


class Replay:
    def __init__(self, rows):
        self.rows = iter(rows)

    def __call__(self, kind, prompt, body):
        assert prompt == prompts[kind]
        return verify_call(kind, body, next(self.rows))

    def done(self):
        assert next(self.rows, None) is None


passes = 0
for question in SAMPLE:
    inp = inputs[question]
    raw = verify_call("Q0", {"题目原文": inp["question"]}, data(OUT / "Q0" / f"{question}.json"))
    conditions = usable_conditions(raw)
    if conditions is None:
        skipped.append(question)
        continue
    inp["conditions"] = conditions
    for v in "ab":
        target_log = Replay(data(OUT / "T" / question / f"{v}.calls.jsonl", lines=True))
        targets = ledger.run_targets(inp, target_log, prompts)
        target_log.done()
        assert json.loads(dump(targets)) == data(OUT / "T" / question / f"{v}.json")
        document_log = Replay(data(OUT / "D" / question / f"{v}.calls.jsonl", lines=True))
        docs, dcalls = ledger.run_docs(inp, targets, document_log, prompts)
        document_log.done()
        assert json.loads(dump([docs, dcalls])) == data(OUT / "D" / question / f"{v}.json")
        chain_log = Replay(data(OUT / "CHAIN" / question / f"{v}.calls.jsonl", lines=True))
        rebuilt = ledger.run_chain(inp, targets, docs, chain_log, prompts, mode="query")
        chain_log.done()
        assert rebuilt == data(OUT / "CHAIN" / question / f"{v}.jsonl", lines=True)
        passes += 1
assert set(skipped) == set(summary["skipped"])
assert passes == summary["passes_completed"] == 2 * (7 - len(skipped))
assert files == {p for p in OUT.rglob("*") if p.is_file()} and len(files) == 7 + 6*passes
assert counts == summary["counts"] and failures == summary["unjudged_reasons"]
slurm = (ROOT / "SLURM.psv").read_text(encoding="utf-8-sig").strip().split("|")
assert slurm[1:3] == ["ledger-sage16", "COMPLETED"] and slurm[4] == "0:0"
attempts = sum(c.get("calls", 0) for c in counts.values())

gold, provenance = read(FOUND / "GOLD_SAGE.internal.json"), read(FOUND / "SAGE_SOURCES.json")
selection = read(ROOT / "SAGE_SELECTION.internal.json")
assert set(gold) == set(provenance["records"]) <= set(selection) and set(SAMPLE) <= set(gold)
assert set(selection) - set(gold) == set(provenance["missing"])
assert all(selection[key]["question_sha256"] == v["question_sha256"] and "train" in v["source_split"]
           and v["source_file"].endswith("_train.parquet") for key, v in provenance["records"].items())
assert all(values and all(isinstance(v, str) for v in values) for values in gold.values())
dsw_root = FOUND / "DSW"
dsw, dsw_gold = read(dsw_root / "SOURCES.json"), read(dsw_root / "GOLD_DSW.internal.json")
assert len(dsw_gold) == 7 and set(dsw_gold) == dsw["selected"].keys()
assert dsw["model"] == "Qwen3.5-9B" and dsw["recorded_trajectories"] == 128
for tid, source in dsw["selected"].items():
    assert (dsw_root / tid / "TERMINAL.json").is_file()
    path = dsw_root / tid / "trajectory.json"
    assert sha256(path.read_bytes()).hexdigest() == source["trajectory_sha256"]
    assert Path(source["source_file"]).name in ("train.jsonl", "train_v1.jsonl")
assert {r["submitted"] for r in dsw["selected"].values()} == {True, False}
annotations = read(FOUND / "V31/SOURCES.json")
roster = set(read(ROOT.parent / "chain-v137-20261126/ROSTER.internal.json")["cases"])
original = Path(annotations["filename"])
rows = (FOUND / "V31/FINAL_ANNOTATIONS.jsonl").read_bytes().splitlines()
source_lines = set(original.read_bytes().splitlines())
assert len(rows) == annotations["stages_copied"] and set(rows) <= source_lines
identity = Counter(json.loads(line)["trajectory_id"] for line in rows)
assert set(identity) <= roster and len(identity) == annotations["trajectories_copied"]
assert roster - set(identity) == set(annotations["missing_trajectory_ids"])
found_files = {"GOLD_SAGE.internal.json", "SAGE_SOURCES.json", "DSW/GOLD_DSW.internal.json", "DSW/SOURCES.json",
               "V31/FINAL_ANNOTATIONS.jsonl", "V31/SOURCES.json"}
found_files.update(f"DSW/{tid}/{name}" for tid in dsw_gold for name in ("trajectory.json", "TERMINAL.json"))
assert found_files == {p.relative_to(FOUND).as_posix() for p in FOUND.rglob("*") if p.is_file()}
verified = dict(result_files=len(files), found_files=len(found_files), attempts=attempts, exact_frozen_replay=True,
                no_designated_gold_in_requests=True, passes=passes, sage_gold=len(gold), dsw_selected=len(dsw_gold),
                v31_trajectories=len(identity), v31_stages=len(rows), v31_missing=len(roster)-len(identity))
save(ROOT / "VERIFIED.json", verified)

lines = [
    "# SAGE 通用性试验与已有数据整理", "",
    f"7 条训练来源轨迹、59 步。完成 {passes} 遍，跳过 {len(skipped)} 条。Slurm `{slurm[0]}` 正常退出。"
    f"采集和写出用时 {summary['request_seconds']:.2f} 秒，共 {attempts} 次请求。",
    "",
    "| kind | 实际调用 | 未判 | 截断 |", "|---|---:|---:|---:|",
]
lines.extend(f"| {kind} | {c.get('calls',0)} | {c.get('unjudged',0)} | {c.get('truncated',0)} |" for kind, c in counts.items())
lines += ["", "Q0 每条共用一份条件。逐步回放通过，显式参考答案字段为零。",
          "", "## 已有数据", ""]
if skipped:
    lines.append("Q0 跳过 " + "、".join(skipped))
for reason, n in failures.items():
    lines.append(f"- `{reason}` {n} 次")
lines += [
    "",
    f"- **SAGE** — 已找到 {len(gold)} 个标准答案映射，覆盖本轮 7 条。"
    "桌面 zip 中冻结的 100 个样本由 2,000 条已有 SAGE 轨迹的三批构成。"
    "已导出样本的原始题源均为 `fangyuan/sage-data` 的 second-round feedback 20k train parquet。"
    "保留的 `long_pilot/sage` 目录按文件名区分训练和独立评测文件，本次只使用训练来源。"
    "用批次、pilot_id、源题号及题面哈希核对答案。"
    " [答案](found/GOLD_SAGE.internal.json) · [逐题来源](found/SAGE_SOURCES.json)",
    f"- **DeepSearch-World** — 从训练去重池的 16 题 × 8 遍中复制 7 条 Qwen3.5-9B 原轨迹、终态和标准答案，"
    f"其中 {sum(r['submitted'] for r in dsw['selected'].values())} 条交卷。原目录 `{dsw['trajectory_root']}`。"
    f"顶层字段为 {', '.join(dsw['top_fields'])}。训练池从 train.jsonl 和 train_v1.jsonl 去重并排除"
    f" {dsw['excluded_heldout_training_overlap']} 个与评测重叠的问题，评测清单有 {dsw['heldout_count']} 题。"
    "同一训练题和种子的 11 月 18 日 Qwen3.5-4B 配对运行也保存了 128 条，见 `deepsearch-world-pilot/pilot-4b-190085/trajectories`。"
    " [路径与分层](found/DSW/SOURCES.json)",
    f"- **V31** — 检索到的 FINAL_ANNOTATIONS 源文件覆盖 {annotations['total_source_trajectories']} 条轨迹、"
    f"{annotations['total_source_stages']} 个 Stage。与冻结的 44 条训练轨迹交集为 {len(identity)} 条、{len(rows)} 个 Stage，已逐行复制。"
    f"其余 {len(roster)-len(identity)} 条在查验位置缺少对应 FINAL_ANNOTATIONS。"
    " [标注](found/V31/FINAL_ANNOTATIONS.jsonl) · [格式、位置及缺失清单](found/V31/SOURCES.json)",
    "",
    "数据整理使用已有文件和历史清单，处理过程为本地读取及集群 CPU Slurm 复制。",
]
write(ROOT / "REPORT.md", "\n".join(lines) + "\n")
print(dump(verified))
