# 前期进度

这里收录截至 2026 年 12 月 13 日的三部分成果。**M2** 把工具交互整理成四列思维链和账本，**M3** 将行为分析和信用事件映射到轨迹位置，**基本框架** 负责 M4–M7 的信用分配与训练更新。

| 想看什么 | 入口 | 已核验的范围 |
| --- | --- | --- |
| M2 定版与复现 | [冻结说明](M2/冻结版-v1/FROZEN_M2_V1.md) · [配置](M2/冻结版-v1/CONFIG_M2_V1.json) · [提示词](M2/冻结版-v1/PROMPTS/) | 可离线重建两遍共 1,374 条请求，回放 E0 的 20 条链与账本 |
| M2 两遍结果 | [第一遍](M2/A6/COMBINED/CHAINS/pass1/) · [第二遍](M2/A6/COMBINED/CHAINS/pass2/) · [账本](M2/A6/COMBINED/LEDGERS/) · [质量报告](M2/A6/QUALITY.md) | A6 开发命题中 C3-4K 为 88/88，C4-1K 为 80/80，分母仅限冻结命题 |
| M3 逐步判定 | [Pilot-11 报告](M3/Pilot-11/REPORT.md) · [提示词](M3/Pilot-11/PROMPT_M3.md) · [逐步分析](M3/Pilot-11/STAGE_ANALYSIS/) | 20 条、173 步均有五项分析，131 行事件、121 行状态，34 条程序提示。仅完成结构检查 |
| M4–M7 训练框架 | [基本框架](基本框架/) · [代码](基本框架/ledger-grpo/) · [接口](基本框架/SCHEMA.md) · [验收报告](基本框架/REPORT.md) | 原框架 67 项测试通过，独立回放 0 差异，合成轨迹完成 1 次参数更新 |

## 如何逐步核对

1. 在 M2 的 [回放链条](M2/冻结版-v1/REPLAY/CHAINS/) 和 [账本](M2/冻结版-v1/REPLAY/LEDGERS/) 中按轨迹编号查找记录。
2. 核对 M3 时从 [实际输入](M3/Pilot-11/INPUTS/) 开始，再依次查看 [原始作答](M3/Pilot-11/OUTPUTS/)、[事件和状态表](M3/Pilot-11/COMPATIBLE_OUTPUTS/)、[位置映射](M3/Pilot-11/MAPPED_OUTPUTS/) 和 [状态历史](M3/Pilot-11/STATE_HISTORY/)。[转换日志](M3/Pilot-11/CONVERSION_LOGS/) 保留异常定位。
3. 对照 [框架实现说明](基本框架/README.md) 阅读事件结算、同题留一比较、步级信用分配和 PPO 更新。

**验证边界**　Pilot-11 沿用 [Pilot-10 的冻结输入](M3/Pilot-11/INPUT_AUDIT.md)。同编号不能证明 M3 直接使用了本目录的 M2 回放产物。三部分各自保留原实验条件，尚未据此验证端到端训练收益。

## 运行效率

- [M2ENG2](M2/M2ENG2/REPORT.md) 每副本并发 48 时，单遍 394.42 秒，两遍估计约 13 分 09 秒。并发 96 时单遍多用 22.01 秒。
- [M3 ENG-01](M3/ENG-01/REPORT.md) 使用 Pilot-10 输入和提示词。全并发加 MTP 用时 581.14 秒，比基准节省 61.53%，多 1 条状态未变化提示。Pilot-11 沿用原配置，[实际成本](M3/Pilot-11/COST.json) 单独记录。

## 固定来源

六个子目录均直接复用原提交的 Git 目录对象。下表可用于核对版本与文件数。此前各轮探索仍可在[信号准备尝试](../README.md#信号准备尝试)中查找。

| 本目录 | 原始提交 | 文件数 |
| --- | --- | --- |
| [基本框架](基本框架/) | [af43b81a735d](https://github.com/slyfeness/ledgercredit-private-review/tree/af43b81a735d55e3feb09db48870d1220e8ac272/%E5%9F%BA%E6%9C%AC%E6%A1%86%E6%9E%B6) | 29 |
| [M2/冻结版-v1](M2/冻结版-v1/) | [6073518f6da0](https://github.com/slyfeness/ledgercredit-private-review/tree/6073518f6da01f06f2b4721746d04bc0f50c36dc/experiments/m2-frozen-v1-20261213) | 810 |
| [M2/A6](M2/A6/) | [a1cf97defe7f](https://github.com/slyfeness/ledgercredit-private-review/tree/a1cf97defe7f044fe5f1ce6396654f2371bb7f62/experiments/chain-local-m2ind-n-a6-20261212) | 2283 |
| [M2/M2ENG2](M2/M2ENG2/) | [0d7c606e2c61](https://github.com/slyfeness/ledgercredit-private-review/tree/0d7c606e2c612d78a3d3902ddb530b3bc613d328/experiments/chain-local-m2eng2-20261213) | 1405 |
| [M3/Pilot-11](M3/Pilot-11/) | [174db31b429e](https://github.com/slyfeness/ledgercredit-private-review/tree/174db31b429ee2ab0ce4b1c1f21b0de2b0a4a4c1/experiments/m3-pilot-11-20261213) | 192 |
| [M3/ENG-01](M3/ENG-01/) | [1a179f1070ee](https://github.com/slyfeness/ledgercredit-private-review/tree/1a179f1070ee9186f77411249ef195347d6a38a1/experiments/m3-eng-01-20261213) | 102 |
