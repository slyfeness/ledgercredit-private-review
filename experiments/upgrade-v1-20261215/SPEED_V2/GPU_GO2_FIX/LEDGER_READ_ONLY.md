# LedgerCredit 训练路径只读核对

在可见的训练入口中，微批为 1，未发现向模型输入添加左侧补齐 token 的代码。没有修改任何 LedgerCredit 代码，也没有运行其训练。

## 12 月基本框架

以下路径相对 `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/basic-framework-20261204/ledger-grpo/`。

| 代码 | 只读结果 |
|---|---|
| src/ledger\_grpo/framework/hf\_backend.py:11–20,24–36 | HF 适配器要求 batch=1，直接调用本地 AutoModelForCausalLM 的原生 forward。具体模型由检查点决定，不能单凭适配器确定为 Qwen3.5。 |
| `src/ledger_grpo/framework/training.py:51–68,72,101–105` | 用原生采样区间建立训练记录，调用单步训练入口。 |
| scripts/hf\_pilot\_train.py:83–93,134–143 | 每条记录直接拼接 prompt 和 completion，再加一维。对齐多 rank 循环次数时重复整条记录并将动作掩码清零，未给输入增加左侧 token。 |
| `../README.md:14–16` | 此版验证的是单进程 CPU，不能由此断言已验证大模型多卡。 |

## 现有 4B HF/FSDP 更新

以下路径相对 `/persist_data/home/weiyu/lanyi/sage_grpo_4b_1000_20261210/`。

| 代码 | 只读结果 |
|---|---|
| `grpo_update.py:29–37,157,173,188,220–285` | 加载 HF 模型，用 Qwen3.5 decoder 层包装 FSDP。支持切换 gated delta 内核。 |
| `grpo_update.py:305–311,323–328,339–343` | 原生 prompt、completion 各自加一维，每 rank 一轮。尾部不足时使用最后一条记录，优势置零。 |
| `speedup_20261211/grpo_update.v2.py:26–31,143,160,278–281,289–293` | 相同的单轮张量构造和调用方式。 |
| `audit_update.py:18,27–29` | 拼接 prompt 和去掉最后一个 token 的 completion，直接传入 HF 主干，无左补齐操作。 |

## 11 月历史四卡路径

- /persist\_data/home/weiyu/lanyi/projects/ledger-grpo-pilot/source/20261112-calibration-workflow-v2/scripts/hf\_pilot\_train.py:83–93,134–137,277–295,368–375 同样按单条原生序列调用外部后端。
- `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/runs/pilot-182516/outcome/step-0001/BACKEND.json:2–7` 记录 Qwen3.5-9B 和外部后端 `/file_storage01/home/weiyu/lanyi/projects/browsecomp-qwen35-9b-grpo-smoke/runs/stability-tenstep-v4/src/train_smoke.py`。本次未找到该历史文件，无法核实其内部 forward。

检查范围限于上述代码。未断言任意上游输入都无预填充，也未对历史训练做数值复验。
