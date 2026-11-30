"""Build the private v2.1.1 verification report and receipt-only delivery."""
from pathlib import Path
import hashlib
import json
import re
import shutil

TASK=Path(__file__).parent
OUT=TASK/'results'
def load(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
code=load('code_binding.json');parity=load('PARITY.json');tests=load('test_runs.json')
smoke=[load(name+'_result.json') for name in ('C_W','A_eff','D')]
assert all(row['state']=='completed' and row['all_finite'] and row['optimizer_steps']==1 for row in smoke)
assert all(not parity[k]['mismatches'] for k in ('per_unit_v211','native_exec_counts','all_counts_one_v21'))
assert parity['reference_test']['stdout_lines_equal'] and all(row['exit_code']==0 for row in tests['runs'])
public=code['code_commit'];private_file=TASK/'PRIVATE_DELIVERY.json'
private=json.loads(private_file.read_text(encoding='utf-8'))['commit'] if private_file.exists() else '本文件所在提交；发布后完整哈希记入本地 REPORT.md 与 PRIVATE_DELIVERY.json'
parts=[f'''# 信用分配 v2.1.1 补丁验证

本轮新增 Judge 请求 0；GPU 请求 0；未操作模型下载、Judge 服务或历史实验结果。16 项参考 SHA-256 均通过。仅 CPU 随机小模型执行了下列 3 个测试优化步，没有产出正式模型快照。

## 提交与修改文件

- 公开分支 `feat/credit-v21`：`{public}`，父提交 `{code['parent_commit']}`；追加提交，无历史改写。
- 私有分支 `impl/credit-v211-20261126`：{private}。
- 修改 `ledger-grpo/src/ledger_grpo/credit/` 下 `utility.py`、`schema.py`、`group.py`、`allocate.py`、`training.py`、`metrics.py`、`providers.py`；更新 `CREDIT_V21.md` 和两份原测试，新增 `tests/test_credit_v211.py`。具体文件和作业源码绑定见 `results/code_binding.json`。
- 改动为实际执行次数时间轴/A_eff、无接收者零容量处理、账本不完整整组回退 A、整批 KS、LiveJudge Q1 提前停默认开启。回退组禁用过程监督与零和信号；显式未对齐单元与 unfinished 仍只保护自身。

## 合成测试、一致性与回归

新增补丁合成测试 **41/41**；信用分配合成测试合计 **107/107**（包含新增测试）。

| 验证 | 结果 |
|---|---|
| 1. v2.1.1 逐单元基准 | 44 条 × 4 配置、6 个伪组 × 2 模式，全字段一致，最大浮点差 **0**；字符串无差异 |
| 2. 参考测试 | `BASELINE_test_credit_v211.txt` 逐行一致，末行 `ALL PASSED` |
| 3. 原生执行次数 | 从实际工具事件去重后，经 `units_from_stages` 和 `to_credit_dict` 推出：44 条、519 条记录、645 次执行，与冻结清单逐项一致 |
| 4. v2.1 兼容 | 显式将所有执行次数设为 1，旧基准全部字段一致，最大差 **0**；新增 `info.executions` 无旧字段可比，单独保留 |
| Ledger-GRPO 全量回归 | 478 通过，1 跳过（可选 tensordict 依赖） |
| Phase1 全量回归 | 183 通过，0 跳过 |
| 冻结输入 | 44 个 ID 均在 664 题训练划分，测试集交集为 0 |
| 公开内容扫描 | 11 个文件，含注释/docstring；长文本和凭据扫描 0 命中；短内容 2 处哈希数字碰撞，经检查非数据泄漏 |

第 1–4 项原始回执见 `results/PARITY.json`、`results/native_exec_counts.internal.json`、`results/test_credit_v211.ported.txt`；全量日志见 `results/ledger_grpo.txt`、`results/phase1.txt`、`results/credit_synthetic.txt`。

## CPU 冒烟

作业 `201220_0` / `201220_1` / `201220_2`，每项 4 CPU、16G、0 GPU。44 条原轨迹按原顺序组成 6 个工程伪组，加 2 条复制轨迹构成一个空账本测试组，共 46 条、7 组、49 个原生序列段、140,454 个生成 token。保留全部原生 token 和上下文。小模型为随机初始化 Qwen3.5 结构、2 层、hidden=32、7,970,240 参数、完整 248,320 词表；每个预设单独初始化后更新 1 步。

| 预设 | loss | 梯度范数 | loss/梯度有限 | 回退组/轨迹 | no_receiver | 优化步 | 脚本耗时（秒） |
|---|---:|---:|---|---:|---:|---:|---:|''']
for row in smoke:
    parts.append(f"| {row['preset']} | {row['loss']:.10g} | {row['gradient_norm']:.10g} | 是 | {row['ledger_fallback_groups']}/{row['ledger_fallback_trajectories']} | {row['no_receiver']} | 1 | {row['seconds']:.3f} |")
d=smoke[-1]['batch_ks']
parts.append(f'''
D 的整批 KS（本次 46 条、原生 token）：C 长度 **{d['C_length']:.8f}**、C 位置 **{d['C_position']:.8f}**、R 长度 **{d['R_length']:.8f}**、R 位置 **{d['R_position']:.8f}**。A_eff/C_W 不打乱，KS 不适用。逐轨迹最大 KS 仍单列在 manifest，未作为汇总。Slurm 最终状态和耗时见 `results/slurm.psv`；各项原始回执见 `results/*_result.json`、`results/*_smoke_manifest.json`、`results/smoke-201220_*.out/.err`。

## 发现的问题与限制（只列出，未另改算法）

1. **KS 未复现指令列出的近似参考数字。** 保留真实 qid、rollout=0、training_step=0，使用参考字符长度的 44 条伪组，合并 KS 为 C 长度 {parity['D_44']['shuffle_ks_batch']['C_length']:.8f}、C 位置 {parity['D_44']['shuffle_ks_batch']['C_position']:.8f}、R 长度 {parity['D_44']['shuffle_ks_batch']['R_length']:.8f}、R 位置 {parity['D_44']['shuffle_ks_batch']['R_position']:.8f}；与独立 ECDF 实算完全一致。冻结基准生成器不携带 qid/rollout；沿用那种省略身份的输入另测值见 `results/D_reference_pseudogroups.json`。指令参考数字未给出完整随机键/长度输入，不能确认差异来源；未调整种子或打乱规则去追平数字。
2. **原轨迹没有采样 logprob。** CPU 冒烟沿用上一轮冻结的随机初始小模型概率作 old/sampling surrogate，绑定旧 bundle SHA、模型配置 SHA 和种子；本次实算抽检差为 0。只能证明接入、梯度与有限性，不能验收原 9B 采样策略的重要性比。
3. **工程伪组跨题。** 用来覆盖完整路径和空账本回退，不是同题 GRPO 的学习效果实验。原生执行数来自工具事件；旧准备包中模型发出但没执行的并行调用不计入本次 `exec_counts`。
4. **参考目录导入产生 Python 字节码缓存。** 16 份冻结文件内容和 SHA-256 未改；清理新增 `reference/__pycache__` 被自动安全审核拒绝（`blocked by policy`），未换方式删除。后续私有校验脚本已关闭字节码写入。
''')
text='\n'.join(parts)
(TASK/'REPORT.md').write_text(text,encoding='utf-8')
if private_file.exists():
    print('Updated local report with delivered private commit; archived report remains immutable.')
    raise SystemExit
delivery=TASK/'delivery/reports/credit-v211-20261126'
delivery.mkdir(parents=True,exist_ok=True)
shutil.copyfile(TASK/'REPORT.md',delivery/'REPORT.md')
scripts=delivery/'scripts';scripts.mkdir(exist_ok=True)
for name in ('verify_private.py','smoke_v211.py','smoke_cpu.py','smoke_v211.sbatch','final_tests.py','scan_public.py','scan_short_content.py','build_report.py'):
    shutil.copyfile(TASK/name,scripts/name)
dest=delivery/'results';dest.mkdir(exist_ok=True)
for p in sorted(OUT.iterdir()):
    if p.is_file() and p.suffix in ('.json','.txt','.psv','.out','.err'):
        assert p.stat().st_size<5*1024**2,p.name
        shutil.copyfile(p,dest/p.name)
files=[p for p in delivery.rglob('*') if p.is_file()]
for p in files:
    s=p.read_text(encoding='utf-8-sig')
    for pattern in (r'\b(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}',r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',r'Bearer\s+[A-Za-z0-9_\-.]{24,}'):
        assert not re.search(pattern,s),p.name
hashes={p.relative_to(delivery).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(delivery/'SHA256.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
print(json.dumps({'delivery_files':len(files)+1,'total_bytes':sum(p.stat().st_size for p in files),'max_file_bytes':max(p.stat().st_size for p in files)}))
