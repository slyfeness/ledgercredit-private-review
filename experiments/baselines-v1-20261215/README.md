# BASELINES_V1 · AMEND1

五个对比方法共用[模型、数据与检索配置](CONFIG.example.json)，本次仅交付 CPU 接口与数值核验，未使用真实题库、模型权重或运行中的服务。

| 复核内容 | 本轮范围 | 入口 |
| --- | --- | --- |
| 运行方式 | 五种方法的配置、命令和边界 | [INTERFACE](INTERFACE.md) · [入口检查](CHECKS/cli.json) |
| 共享设置 | 保持各原脚本设置，既有对照列原样保留 | [SETTINGS_DIFF](SETTINGS_DIFF.md) · [逐行索引](SCRIPT_DEFAULTS.md) |
| 公式与实现 | 保留论文与官方代码之间的差异和未定项 | [ALGO_CHECK](ALGO_CHECK.md) |
| 固定输入 | 5 种方法 × 3 个批次 × 每批 8 条，共 120 条合成轨迹 | [UNIT_IO](UNIT_IO/) · [数值回放](CHECKS/replay.json) |
| 数据格式 | 同 5 道合成题写入和回读 3 种 Parquet，检查 ID、答案与顺序 | [合成题](FIXTURES/questions.jsonl) · [转换回执](CHECKS/conversion.json) |
| 版本和接口 | 三个固定训练仓库，EG 按论文实现 | [COMPAT](COMPAT.md) · [代码](CODE/) · [差异](PATCHES/) · [单测](CHECKS/tests.txt) |

## SMOKE_V1 撤回

仅取消了本任务此前提交的七天四卡申请。时间来自 [Slurm 记账回执](CHECKS/cancel.psv)。

| 作业 | 提交 UTC | 取消前 | 取消 UTC | 最终状态 |
| --- | --- | --- | --- | --- |
| 228864 · lanyi-smoke-v1 | 2026-12-15 19:30:06 | PENDING，AssocGrpGRES | 2026-12-15 19:45:45 | CANCELLED，Start=None |

芝加哥当地时间为同日 13:30:06 提交、13:45:45 取消。该申请未占卡，未取消其他作业。AMEND1 没有提交新的 GPU 作业，没有启动 Judge 或检索服务，没有进行冒烟测试或训练。LedgerCredit 及其 M3 → M4 适配器不在本次变更范围。

## 复现与版本

修订指令 CODEX_INSTRUCTION_BASELINES_V1_AMEND1.md 的 SHA-256 为 `11e1669d001ff52eb4fd000134e5023ca4c3c47bc939cc37a5539a86d5bcba59`，执行前已按同目录清单核对。

- [前一版](https://github.com/slyfeness/ledgercredit-private-review/commit/31a3512e7b167d3524d884ce0c869a92bd15f495)保留在分支历史中。当前目录不再收录原版的真实数据转换脚本、针对特定模型的检查脚本及其运行回执。ALGO_CHECK 中的 searchR1_musique 是此前的路由示例，合成用例通过 nq 路由生成，均不代表本轮选择了训练集。两张对照表和 15 份固定样例通过[逐文件校验](CHECKS/frozen.sha256)。
- [Slurm 作业](CHECKS/slurm.psv)只申请 CPU。228890、228892 与 228893 在通用接口写入前检测到缺失，228888 启动较慢，实际运行到接口用例时实现已经写入。228897 的 18 个单测通过，228899 逐一测试五个命令的输出。算法用例在固定源码上执行，未验证完整训练栈、在线工具调用、真实数据训练或收敛效果。
- [文件清单](SHA256SUMS)覆盖除清单自身外的交付文件。
