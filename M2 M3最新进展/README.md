# M2 M3最新进展

这里汇总 **M2 冻结版 v1** 和 **M3 Pilot-20 位置解析修补版** 的配置、提示词和配套代码。M2 负责把 Agent 轨迹整理为四列思维链，M3 读取已有四列链并判定信用事件。

| 项目 | M2 冻结版 v1 | M3 Pilot-20 |
|---|---|---|
| 实际配置 | [CONFIG_M2_V1.json](M2/CONFIG_M2_V1.json) | [CONFIG.json](M3/CONFIG.json) |
| 提示词 | [四列原文和用户消息模板](M2/PROMPTS/) | [Judge 原文](M3/PROMPT_M3_PILOT20.md) · [相对 P19 的修改](M3/PROMPT_DIFF_P19_P20.txt) |
| 实现 | [请求、解析、账本和调度](M2/CODE/) | [驱动、解析和位置映射](M3/CODE/) |
| 调用方式 | 四列独立，只提供当前片段 | 一次读取完整四列链 |
| 思考 | C1、C2 关闭，C3 预算 4096，C4 预算 1024 | 开启，不传额外思考预算 |
| MTP | 关闭 | 开启，投机长度 2 |
| 每副本并发 | 48 | 40，四组共 80 条同时发出 |

两版均使用 Qwen3.8-27B、vLLM 0.19.1、两个 TP2 副本，temperature 0.6、top_p 0.95，不传 seed。输出预算为 98,304 减去实际模板输入 token 数。切换阶段时需留意 MTP 和思考预算的区别。

## 固定版本与复现材料

- [M2 完整冻结包](https://github.com/slyfeness/ledgercredit-private-review/tree/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213/) · [冻结说明](https://github.com/slyfeness/ledgercredit-private-review/blob/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213/FROZEN_M2_V1.md) · [离线自检记录](https://github.com/slyfeness/ledgercredit-private-review/blob/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213/SELF_CHECK.json)
- [Pilot-20 完整实验](https://github.com/slyfeness/ledgercredit-private-review/tree/fb46a1bdd4f0f06d7c02c2fc94b43633f6b59a0b/experiments/m3-pilot-20-20261214/) · [运行和映射修补报告](https://github.com/slyfeness/ledgercredit-private-review/blob/fb46a1bdd4f0f06d7c02c2fc94b43633f6b59a0b/experiments/m3-pilot-20-20261214/REPORT.md) · [位置回归核验](https://github.com/slyfeness/ledgercredit-private-review/blob/fb46a1bdd4f0f06d7c02c2fc94b43633f6b59a0b/experiments/m3-pilot-20-20261214/MAPPING_AUDIT.json)

配置、提示词和 Python 代码均按原始字节同步，未重新推理。M2 的 Shell 脚本保留在冻结包，可直接查看[环境设置](https://github.com/slyfeness/ledgercredit-private-review/blob/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213/CODE/local_env.sh)、[服务启动](https://github.com/slyfeness/ledgercredit-private-review/blob/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213/CODE/serve_sep.sh)和[批量运行](https://github.com/slyfeness/ledgercredit-private-review/blob/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213/CODE/batch.sh)。M3 的 CONFIG.json 记录原运行参数，解析代码包含后续离线修补。B20 只拆表，C20 使用 Pilot-11 的位置表。运行与复放需要原实验的输入、环境和依赖文件，可从上方固定版本查找。此处不重复存放轨迹、模型请求或回答。

[SHA256SUMS](SHA256SUMS) 可用于校验本目录中除校验清单自身以外的所有文件。
