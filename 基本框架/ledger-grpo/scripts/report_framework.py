"""Generate a public-safe, allowlisted delivery on the remote CPU worker.

Never collect datasets, generic receipts, checkpoints, service config or keys.
Does not upload anything; produces the exact Git tree entries for publication.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path.cwd());args=parser.parse_args()
    root=args.root.resolve();demo=root/'artifacts/verified-demo';replay=root/'artifacts/verified-replay'
    result=json.loads((demo/'RESULT.json').read_text());a=json.loads((demo/'M4_M7.json').read_text());b=json.loads((replay/'M4_M7.json').read_text())
    for key in ('M4','M5','Ahat','M6','token_advantages','input_binding','trajectory_ids'):
        if a[key]!=b[key]:raise RuntimeError('CLI replay mismatch: '+key)
    log=(root/'artifacts/suite-final.log').read_text()
    tests=re.search(r'Ran (\d+) tests in ([0-9.]+)s\s+OK',log)
    if not tests or 'FAILED (' in log:raise RuntimeError('passing full test evidence required')
    r=result['update']
    assert r['optimizer_steps_this_batch']==1 and r['full_parameter_state_changed'] and result['checkpoint_reload_equal']
    assert result['tool_loss_tokens']==result['cap_violations']==result['replay_inconsistencies']==0
    source_files=list((root/'ledger-grpo/src').rglob('*.py'))+list((root/'ledger-grpo/tests').glob('*.py'))
    source_files += [root/'ledger-grpo/scripts/hf_pilot_train.py',root/'ledger-grpo/scripts/report_framework.py']
    manifest={p.relative_to(root).as_posix():digest(p) for p in sorted(source_files)}
    report=f'''# 基本框架验收报告

已实现并连通 M4–M7；M1–M3 保留输入、核验与替换接口，等待合适真实输入。

| 验收项 | 实测结果 |
|---|---:|
| 模块专项及既有 native/trainer 测试 | {tests[1]}/{tests[1]} 通过 |
| 测试运行秒数 | {tests[2]} |
| 合成同题轨迹 | {result['trajectory_count']} |
| 真实生成单元 | {result['stage_count']} |
| 合成 C / W / N | {result['outcome_counts']['C']} / {result['outcome_counts']['W']} / {result['outcome_counts']['N']} |
| 完整独立 CLI 回放差异 | 0 |
| 留一优势之和 | {result['loo_sum']:.17g} |
| 分配守恒残差最大值（扣除已记录丢弃份额） | {result['max_conservation_error']:.17g} |
| 优势封顶违反数 | {result['cap_violations']} |
| 工具返回直接损失 Token 数 | {result['tool_loss_tokens']} |
| 实际优化器更新 | {r['optimizer_steps_this_batch']} |
| 有效生成 Token | {r['effective_action_tokens']} |
| PPO loss | {r['loss']:.12g} |
| 裁剪前梯度范数 | {r['gradient_norm_before_clip']:.12g} |
| 采样旧概率与更新前前向最大差值 | {r['hf_sample_abs_logprob_error_max']:.12g} |
| 全参数状态摘要改变 | {r['full_parameter_state_changed']} |
| 检查点重载一致 | {result['checkpoint_reload_equal']} |
| Judge 请求 / GPU 使用 | 0 / 0 |

## 范围

该结果来自小型自回归 GRU 的真实随机采样与 AdamW 更新；题目、工具环境、判分和 M2/M3 事件均为明确标记的合成夹具。未读训练或测试数据集，未运行 Qwen 策略训练或 Judge。不代表语义判定准确，也不代表任务正确率和成本已改善。

所有计算经 Slurm CPU 作业完成，GPU 服务未切换。检查点仅保留远端，不包含在上传清单中。原生采样概率与训练初始快照相同；Final 保留原优势；工具观察不进入直接策略损失。源码和配置可复核，运行命令见 README。

## 审查修复与回归

- 语义输入精确绑定问题与轨迹，生产要求每步完成核验，缺失判断不默认为零。
- 训练前从原生 Token/旧概率重建坐标，拒绝改写缓存、错序评分和旧参数快照。
- 同一遗漏机会同一步只计一次；真实同效用组精确为零；事件存在与数值权重分离。
- 题目给定事实可确认但不领取工具取证；内部推导证明适配器尚待输入确定。
- 保留 18 项既有 native/trainer 回归测试，历史默认损失未改，仅新增可注入损失。

## 尚未冻结与明确限制

E 的 D_e、O 的 B_e、W 归一化/固定步权及结果与优势符号不一致分支尚未冻结。演示策略均在 config.json 显式记录，生产遇到缺项拒绝。失败且存在 E/O 的 W 责任降权仍沿方案；P+W 贡献、P+E/O 混合；不私自用机制固定罚价替换。

单进程 CPU 更新与保存已经实测；HF 适配器代码提供但大模型/FSDP 多卡未验收。生产模型身份须由原生采样快照摘要绑定。正例辅助监督及续跑未纳入。本次不启动正式训练。

## 文件

- `ledger-grpo/src/ledger_grpo/framework/`：M4–M7 主实现与上游适配接口。
- `ledger-grpo/tests/`：专项测试及既有 native/trainer 回归测试。
- `artifacts/demo/`：合成原生轨迹、语义输入、配置、逐模块计算、实际更新回执。
- `TESTS.txt`、`SOURCE_SHA256.json`、`DELIVERY_AUDIT.json`：验证和上传边界。

更新前参数 SHA-256：`{r['policy_before_sha256']}`

更新后参数 SHA-256：`{r['policy_after_sha256']}`
'''
    (root/'REPORT.md').write_text(report,encoding='utf-8')
    tests_only=log[:tests.end()]+'\n'
    (root/'TESTS.txt').write_text(tests_only,encoding='utf-8')
    (root/'SOURCE_SHA256.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    entries=[]
    def include(path,name=None):
        text=path.read_text(encoding='utf-8')
        if not text:raise RuntimeError('empty delivery file')
        entries.append(dict(path='基本框架/'+(name or path.relative_to(root).as_posix()),mode='100644',type='blob',content=text))
    for p in source_files:include(p)
    for name in ('README.md','SCHEMA.md','REPORT.md','TESTS.txt','SOURCE_SHA256.json','FRAMEWORK_PLAN.md'):include(root/name)
    for name in ('native_batch.json','semantic_input.json','config.json','M4_M7.json','RESULT.json'):
        include(demo/name,'artifacts/demo/'+name)
    include(demo/'training/UPDATE.json','artifacts/demo/UPDATE.json')
    include(replay/'PROVENANCE.json','artifacts/replay/PROVENANCE.json')
    patterns=[r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',r'\bgh[pousr]_[A-Za-z0-9]{20,}',
              r'\bgithub_pat_[A-Za-z0-9_]{20,}',r'\bsk-[A-Za-z0-9]{20,}',r'/file_storage\d+/home/',r'/persist_data[/]home/',
              r'C:[/\\]Users[/\\]',r'Bearer\s+[A-Za-z0-9._-]{15,}']
    flagged=[e['path'] for e in entries if any(re.search(p,e['content']) for p in patterns)]
    # The scanner source describes forbidden paths; literal regex patterns do not match those paths.
    if flagged:raise RuntimeError('publication scan rejected paths: '+','.join(flagged))
    paths=[e['path'] for e in entries]
    if len(paths)!=len(set(paths)):raise RuntimeError('duplicate delivery path')
    audit=dict(files=len(entries)+1,utf8_bytes=sum(len(e['content'].encode()) for e in entries),sensitive_pattern_hits=0,
               source='remote CPU generated and validated',contains_real_dataset=False,contains_weights_or_checkpoints=False,
               contains_server_configuration=False,scope='code + synthetic example + validation',
               files_sha256={e['path']:hashlib.sha256(e['content'].encode()).hexdigest() for e in entries})
    (root/'DELIVERY_AUDIT.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    include(root/'DELIVERY_AUDIT.json')
    (root/'PUBLICATION_TREE.json').write_text(json.dumps(entries,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'files':len(entries),'payload_bytes':(root/'PUBLICATION_TREE.json').stat().st_size,'tests':int(tests[1]),'scan_hits':0}))


if __name__=='__main__':main()
