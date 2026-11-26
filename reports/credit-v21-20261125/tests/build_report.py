"""Build the private delivery report only after all mechanism runs finish."""
import argparse
import json
from pathlib import Path
import subprocess


PRESETS = ['A','A_eff','B','B_W','C','C_W','C_uniform','clear_only','D',
           'C_W_privileged','C_W_masked_nll','C_W_zero_sum','C_W_q05']


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--task', type=Path, required=True)
    p.add_argument('--repo', type=Path, required=True)
    args = p.parse_args()
    task, repo = args.task, args.repo
    results = task/'private_tests'/'results'
    smoke = results/'smoke'
    reports = {}
    for path in sorted(smoke.rglob('*.json')):
        value = read(path)
        if isinstance(value, dict) and value.get('configuration') in PRESETS and value.get('state') == 'completed':
            reports[value['configuration']] = value
    if set(reports) != set(PRESETS):
        raise RuntimeError('smoke configurations not complete: '+str(set(PRESETS)-set(reports)))
    for row in reports.values():
        assert len(row['steps']) == 3 and all(s['all_finite'] for s in row['steps'])
        assert row['coverage_exactly_once'] and row['total_generated_tokens_across_three_steps'] == 195140
    assert any(s['auxiliary_nll'] > 0 for s in reports['C_W_masked_nll']['steps'])
    parity = read(task/'results'/'parity'/'SUMMARY.json')
    replay = read(results/'ledger_replay.internal.json')
    validation = read(results/'trainer_validation.json')
    tests = read(task/'results'/'test_runs.json')
    align = read(results/'alignment.internal.json')
    prep = read(results/'prepare_smoke.internal.json')
    jobs = read(smoke/'jobs.json')
    verified = read(smoke/'VERIFIED_SUMMARY.json')
    public = subprocess.check_output(['git','rev-parse','HEAD'], cwd=repo, text=True).strip()
    files = subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',public],cwd=repo,text=True).splitlines()
    lines = [
        '# 信用分配 v2.1 接入回执', '',
        f'代码：`slyfeness/redundancy-mechanism-analysis`，`feat/credit-v21`，`{public}`。',
        '真实数据测试与结果：`slyfeness/ledgercredit-private-review`，`impl/credit-v21-20261125`；本文件所在提交即私有结果提交。',
        '本轮没有调用 Judge、没有正式训练、没有读取预训练模型参数；397B 下载与现有 GPU 服务均未改动。CPU 冒烟仅更新独立随机小模型，未发布任何策略快照。', '',
        '## 代码与测试', '',
        f'新增或修改 {len(files)} 个文件。模块说明见公开分支 `ledger-grpo/CREDIT_V21.md`，完整文件清单见文末。',
    ]
    for run in tests['runs']:
        lines.append(f"- `{run['suite']}`：{run['passed']} 通过，{run['failed']} 失败，{run['skipped']} 跳过。")
    lines += [
        '- 唯一跳过项为旧测试的可选 `tensordict` 依赖；信用模块合成测试全部运行。',
        '- 10,000 组随机分配性质测试、手算 PPO、零梯度掩码、整组抽样修正、跨优化步冻结旧概率均通过。',
        '- 参考目录最初与完成前的 12 项 SHA-256 均匹配。公开长文本扫描 30 个文件、6,570 个候选；补充扫描 44 个短答案、634 个查询、44 道题和 7,848 个条件全文/片段。最终无需要删除的命中；2 个短答案在提示词 SHA 中的匹配，经检查属于数字碰撞。',
        '- 隐私修正：初次公开提交曾包含参考账本 docstring 的两处真实答案示例。已仅替换这两处注释示例，并改写本轮公开分支提交；可执行 AST 与私有原版相同。未改 main 或冻结参考。分支历史修正不等于已确认 GitHub 缓存清除了旧对象。', '',
        '## 一致性与回放', '',
        f"- 44 条 × 4 配置及 6 个伪组 × 2 模式：最大浮点差 `{parity['max_float_difference']}`，字符串/结构不一致 {len(parity['mismatches'])}；参考测试输出逐行相同，`ALL PASSED`，审计 JSON 相同。",
        f"- 账本重算 a/b 共 {replay['ledger_recompute']['steps']} 步全部一致；schema {validation['schema_rows']} 条、{validation['schema_field_checks']} 项字段检查，失败 {validation['schema_failures']}。",
        '- a 遍 44 条/519 步完整请求回放：找不到请求 0，records 不一致 0，derived 不一致 0。STATE 的 derived 没有额外的外部补写字段。',
        '- Q1 提前停：446/519 步；每步 Q1 从 3 降至 2.140655，总逻辑调用从 8.400771 降至 7.541426；包含录好的解析重试时为 8.450867 → 7.591522。以上全部是离线重放计数。',
        '- Q2 真实回放缓存命中 0；合成同组 8 条测试命中 7 次，键覆盖模型、解码设置、提示词、条件、片段、目标和候选。',
        f"- Q5 可跳过 {replay['q5_audit']['eligible']}/{replay['q5_audit']['total']} 次；清空这些排除的 basis/valid 后，机制与默认/特权信用均无变化。默认仍不启用跳过。",
        '- 冻结建链源码与六份提示词哈希见 `tests/results/ledger_replay.internal.json`。', '',
        '## 原生单元对齐', '',
        '- 44 条全部来自训练集；0 条属于冻结的 166 题测试集。源模型为 Qwen/Qwen3.5-9B。',
        f"- {align['model_calls']} 次模型调用全部保存原生 token ID，包含 {align['tool_calls']} 个工具调用单元；没有原生采样 logprob。生成 token 总数 {align['generated_tokens']}，未重新分词生成文本。",
        '- 6 条轨迹的第 7 单元（138、228、282、410、551、669）发出了 3 个并行调用，但预算只执行了前 2 个；STATE 查询与实际执行参数全部相符，与完整发出参数不符。这 6 个单元按 K 保护，不把其他单元一并废弃。',
        '- 551 的第 8 次模型输出是未完成的工具调用文本：保留其生成 token 和成本，作为 K，不伪造 F 或提交。原始数据共 7 个保护单元；全错特殊组复制后冒烟批次为 8 个。',
        '- 返回 token 成本由原始实际执行返回文本经本地 Qwen3.5 tokenizer 编码；输入与工具返回不参与策略损失。', '',
        '## 小模型机制冒烟', '',
        '- CPU 随机初始化 Qwen3.5：2 层原生线性注意力、hidden=32、7,970,240 参数、完整 248,320 词表；使用本地真实 tokenizer（248,077 项），未下载和加载预训练参数。',
        '- 44 条原轨迹 + 全错 8 条 + 同一轨迹复制 8 份，共 60 条。每配置划成 3 个固定轨迹 minibatch，各做 1 个优化步；三步并集完整覆盖全部 60 条/195,140 个生成 token，完整因果上下文不截断。',
        '- 统一冻结初始小模型的 old logprob，所有配置使用同一初始化；由于源轨迹没有采样 logprob，smoke 中显式将其视为初始小模型概率，不能据此声称验证了 9B 的真实采样重要性比。',
        '- 固定损失分母为原始 60 条批次 × 11,423 生成 token 上限。全词表投影分块反向与稠密版本的数值/梯度核验通过。生产 HF worker 的跨 epoch 缓存路径另由合成测试覆盖。',
        '- 使用原生上下文的可合并前缀减少重复前向；原 44 条从 539 次调用表示为 47 段，共 1,949,113 个上下文 token，不改变任一生成 token 的因果前缀。', '',
        '| 配置 | 三步 loss | 三步梯度范数 | 三步秒数 | 全部有限 | A≠Â token占比 | 最大绝对优势比 | 容量不足/丢弃量 | C/R/K/F 单元占比 |',
        '|---|---|---|---|---|---|---|---|---|',
    ]
    def triple(steps, key):
        return ' / '.join(f"{s[key]:.6g}" for s in steps)
    for name in PRESETS:
        row = reports[name]
        metric = row['credit_metrics']['credit']
        fractions = '/'.join(f"{metric['role_unit_fractions'][r]:.4f}" for r in ['C','R','K','F'])
        lines.append(f"| {name} | {triple(row['steps'],'loss')} | {triple(row['steps'],'gradient_norm')} | {triple(row['steps'],'seconds')} | 是 | {row['advantage_changed_token_fraction']:.4%} | {metric['advantage_ratio_max']:.6g} | {metric['infeasible_count']} / {metric['dropped_mass']:.6g} | {fractions} |")
    lines += [
        '', '表中比值只对非零 Â 定义；zero_sum 的零基准组单列非零 token 数及 κ·α_zs 上限，不把该比值当作其整体封顶。',
        '完整逐步日志、token 角色占比、D 的各分层 KS 距离、过程监督与零和路径计数见 `tests/results/smoke/`。',
        f"13 个主作业并行墙钟 {verified['main_parallel_wall_seconds']:.0f} 秒（39 分 27 秒）；统一 old 概率计算 {verified['initial_old_policy_freeze_seconds']:.3f} 秒，所在冻结作业总耗时 4 分 37 秒。39 个优化步均成功，无非有限 loss/梯度。",
        f"masked_nll 实际选中 {verified['nll_selected_tokens']} 个 token，三步辅助项均为正；zero_sum 实际改变 {verified['zero_sum_nonzero_signal_tokens']} 个 token/{verified['zero_sum_nonzero_signal_units']} 个单元；q=0.5 实际抽中 {verified['q05_sampled_groups']}/{verified['q05_groups']} 组。",
        'zero_sum 的最大相对比值为 176.643，是独立 α_zs 信号除以很小的 Â；参考转移和附加零和信号分别受 κ|Â| 与 κ·α_zs 限制。零 Â 下另有 19,304 个非零 token。D 只保证实现的分层置换约束，不声称观察到的长度/位置分布完全平衡。',
        f"D 的 KS 汇总：`{json.dumps(reports['D']['credit_metrics']['modules']['shuffle_ks_max'],ensure_ascii=False)}`。",
        f"CPU 作业：预检 {jobs['preflight']}，准备 {jobs['prepare']}，最长输入 {jobs['largest']}，线程核对 {jobs['threads']}，统一 old 冻结 {jobs['freeze']}；13 个主作业 {min(jobs['configurations'].values())}–{max(jobs['configurations'].values())}。未申请 GPU。",
        '- 真实 4B 优化步与可选 20×8 预采样未做：本轮保持现有模型/Judge 服务，未申请或切换 GPU。', '',
        '## 保留的参考行为与边界', '',
        '1. 参考 allocate 的 no_receiver/nothing_to_move 分支保持原 Â；因此“成功 R 必为零 / 失败 C 必为零”有无接收侧的边界例外。随机性质测试覆盖有 C/R 两侧的情况，边界另有测试，未改参考。',
        '2. O1 的对象追踪约束依赖上游 ledger 产出的 missed/unused；extract_events 没有另一次显式 pursued 成员检查。此处按参考保留，不能将其描述为独立的二次语义校验。',
        '3. 仅有 A 条件时，参考 condition_weights 的总权重为 0.5；没有普通条件的退化输入未重新归一化。',
        '4. 原 v134 主脚本未走线程池的 Q2 路径有重复参数问题；历史冻结运行使用线程池。可替换管道按历史有效路径渲染，完整录制请求回放逐字一致。',
        '5. 一致性验收用参考的字符成本与 costs=None；真实训练路径用原生生成 token 和返回成本，不能混称二者数值相同。',
        '6. CPU 执行包与公开提交的差异为 config.py 末尾空行、Git 换行规范化及 ledger.py 两处 docstring 示例脱敏；去除 docstring 后可执行 AST 相同，运行包未改，见 source_public_differences.json 与 PUBLIC_LEDGER_AST_EQUIVALENCE.json。', '',
        '## 明确保留的桩', '',
        '- 续跑：触发、分叉点、模拟小组 LOO、等额对照结构已实现；真实前缀采样与并入主损失仍为 TODO。',
        '- DRACO 分配、DeepSearch-World/SAGE/SciCode 适配为显式 NotImplementedError。SAGE 提交工具映射 F、SciCode 需求首次验证的定义仍待接入。',
        '- HTTP Judge 传输已写配置与调用接口，默认不连接；第二遍复核只实现优先级选择和低置信合并。实际 Judge/正式同题八条训练尚未启动。', '',
        '## 公开文件清单', '',
    ] + ['- `'+name+'`' for name in files]
    (task/'REPORT.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps({'configurations':len(reports),'optimizer_steps':39,'report':str(task/'REPORT.md')}))


if __name__ == '__main__':
    main()
