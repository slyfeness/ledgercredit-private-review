# 四个对比方法的强化学习接口

GRPO、CW-GRPO、EG-GRPO 和 GiGPO 共用一个初始模型和聊天模板。四个入口均跳过各自的 SFT，并显式关闭从旧检查点自动恢复。本轮只验证 CPU 接口，没有加载真实权重、转换真实数据、启动服务或训练。

|检查|结果|记录|
|---|---|---|
|方法白名单、共享模型、检索参数与合成题转换|4 项通过|[测试](RL_ONLY/tests.txt)|
|合成题往返|5 题 × 2 种格式，全部一致|[四个入口及数据格式](RL_ONLY/interfaces.json)|
|固定样例复算|4 方法 × 3 组 × 8 条，共 96 条、276 轮，12 组与固定记录一致|[逐组回执](RL_ONLY/replay.json)|
|SMOKE_V1|只取消 228864，未启动|[Slurm 记录](CHECKS/cancel.psv)|

## 当前版本

- [配置及各方法命令](INTERFACE.md) · [适配器](CODE/rl_only.py) · [配置示例](CONFIG.example.json) · [CPU 验证入口](CODE/verify.sbatch)
- [设置差异](RL_ONLY/SETTINGS_DIFF.md) · [脚本参数索引](RL_ONLY/SCRIPT_DEFAULTS.md) · [算法核对](RL_ONLY/ALGO_CHECK.md) · [兼容性](RL_ONLY/COMPAT.md) · [本轮补丁](RL_ONLY/PATCHES)
- 固定输入和输出分为 [GRPO](UNIT_IO/GRPO)、[CW-GRPO](UNIT_IO/CW-GRPO)、[EG-GRPO](UNIT_IO/EG-GRPO) 和 [GiGPO](UNIT_IO/GiGPO)。每种都有全对、全错和混合三组。EG 使用论文实现，未接入真实证据或结果提供方。
- [CPU 作业](RL_ONLY/slurm.psv) · [保留文件校验](RL_ONLY/preserved.sha256) · [全包校验](SHA256SUMS)

228915 是接口实现前的反向验证，按预期因缺少四方法入口失败。实现后 228918 的四项检查全部通过。

SMOKE_V1 已撤回。芝加哥时间 2026-12-15 13:30:06 提交，13:45:45 取消。取消前为 PENDING，原因 AssocGrpGRES。未分配 GPU。未操作其他现有作业或 LedgerCredit 方法。

## 历史文件

[上一提交](https://github.com/slyfeness/ledgercredit-private-review/commit/3885c1a19b89ef4897782100ceabb971936a17bc) 的五方法材料保留。根目录旧版设置表、算法表、兼容性表、脚本索引、PATCHES 和 CHECKS 属历史记录。当前以 RL_ONLY 和本页列出的四个入口为准。DeepRAG-RL 已退出对比，其已有代码、补丁和单测原样保留，没有执行该方法的测试、环境检查或迁移。
