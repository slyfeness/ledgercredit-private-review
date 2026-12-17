# THINK_HOLD 与显存诊断

CW 和 GiGPO 已恢复原生动作解析，新的测速标记为 `parse=native`。旧过滤结果保留为独立记录。

暂停时只停止了本轮 Slurm 步 `227951.834` 和 `227951.797`。作业 `227951` 继续运行，停止两步后四卡读数为 0 MiB。阻断时正在进行过滤版 GiGPO 4B 的显存占比 0.50 试验，缺少完整结果。

## 保存轮次的结构复放

分组以最后一个 `</think>` 为界，与已撤回的过滤规则对应。i 含边界之后的完整动作，ii 有边界但只在此前发现动作，iii 缺少边界但有动作，iv 没有完整动作。标签位置示例只列出结构和字符偏移。

| 存档 | 轮数 | i | ii | iii | iv |
| --- | ---: | ---: | ---: | ---: | ---: |
| CW 4B 结构 | 516 | 229 | 170 | 0 | 117 |
| CW 4B 长度截停轮按原生流程不解析 | 516 | 228 | 169 | 0 | 119 |
| GiGPO 4B 搜索和交卷 | 128 | 14 | 2 | 12 | 100 |
| GiGPO 4B 仅搜索 | 128 | 11 | 0 | 12 | 105 |

CW 4B 有 146 轮在最后边界的前后都能识别出调用。有 170 轮在改用第一个边界时会改变分类。各类别以保存的生成 token 重放。其原生解析仍复核到 2,754 个调用，128 条轨迹的记录逐条匹配。GiGPO 的 128 轮是原有接线小批，搜索和交卷都计时归类的有效性与存档 128/128 一致。其 21 个有效动作与结构性完整动作是两种口径。

保存的采样序列中，CW 4B 的 514 轮最后一个 token 为 `<|endoftext|>`，2 轮达到 10,000 上限且尾部没有可见 EOS 或动作结束标记。GiGPO 接线批的 115 轮达到 512 上限，其余 13 轮最终为 `<|endoftext|>`，前一个 token 都是 `<|im_end|>`。两批都没有以 `<|im_end|>` 或动作结束标签作为最后保存 token 的轮次。旧存档未逐轮保存服务端停止匹配项，表述以采样 ID 为依据。

- CW 4B ii（half=A01, batch_row=0, round=1）`</think>@401` → `<tool_call>@411` → `</tool_call>@548` → `<|im_end|>@560` → `<think>@588` → `</think>@597` → `<tool_call>@607` → `<|im_end|>@7831` → `<think>@7859` → `</think>@8357` → `<answer>@8527` → `</answer>@8543` → `<|im_end|>@8552` → `<|endoftext|>@8563`。
- CW 4B ii（half=A01, batch_row=0, round=3）`</think>@2393` → `<tool_call>@2403` → `</tool_call>@2536` → `<|im_end|>@2548` → `<think>@2576` → `</think>@3959` → `<tool_call>@3969` → `<|im_end|>@4108` → `<think>@4136` → `</think>@4920` → `<answer>@5379` → `</answer>@5395` → `<|im_end|>@5404` → `<|endoftext|>@5415`。
- CW 4B 的 iii 类为 0。
- GiGPO 4B ii（file=trajectory-003.json, round=0）`</think>@230` → `</think>@269` → `</think>@305` → `</think>@384` → `</think>@505` → `</think>@569` → `</think>@791` → `</think>@1275` → `</think>@1334` → `</think>@1541` → `</think>@1768` → `</think>@1958` → `</think>@2024` → `</think>@2221`。
- GiGPO 4B ii（file=trajectory-032.json, round=0）`<answer>@1714` → `<answer>@1811` → `</answer>@1825` → `</think>@1902` → `<think>@1947` → `</think>@1955` → `</think>@2032`。
- GiGPO 4B iii（file=trajectory-007.json, round=1）`<search>@326` → `</search>@335`。
- GiGPO 4B iii（file=trajectory-008.json, round=2）`<search>@1170` → `<search>@1382` → `</search>@1391` → `<search>@2004` → `</search>@2013`。

完整机器读数见 [THINK_HOLD_STRUCTURE.json](PROOF/THINK_HOLD_STRUCTURE.json)。

## LedgerCredit 自有作答流程

祝融 `/persist_data/home/weiyu/lanyi/projects/新实验/scripts/successful_trajectory_redundancy/phase06_runtime.py` 第 10–11、42、130、158–169、191–205 行记录 Qwen3.5-9B 本地配置和客户端的真实派发路径。 `phase10_server.py:6` 同样设置 `--reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder`。客户端使用非流式请求和 `tool_choice=auto`，保存 `reasoning_content`，只将响应的结构化 `tool_calls` 交给执行器。达到长度上限时保存结果后结束。

安装版本为 vLLM 0.19.1。 `entrypoints/openai/chat_completion/serving.py:1374–1395` 先把生成拆成 reasoning 和 content，再把 content 传给工具解析器。 `reasoning/qwen3_reasoning_parser.py:74–91` 使用字符串分割确定正文起点。开思考但缺少结束标记时返回空正文。因此，被服务识别进 reasoning 的字符串不会直接派发为工具。这个实现的分割方式与已撤回的取最后一个结束标记不同。

## GiGPO 正常化与更新比例

`gigpo/core_gigpo.py:161,174–240` 调用 episode 归一化时使用默认 `compute_mean_std_cross_steps=True`，同题所有步行参与均值及样本标准差。从 128 行接线批重算 63,009 个生成 token 的最终优势，最大差为 0。每轨只取首行的复算最大差为 2.24880。详见 [重新计算](PROOF/THINK_HOLD_GIGPO_EPISODE.json)。

4 卡、序列并行 1 时，`fsdp_workers.py:144–159` 将 512 行 mini-batch 除以数据并行 4，得到每卡 128。 `ray_trainer.py:994–1005` 等行数分配。 `dp_actor.py:373–375,448–451` 在固定微批下对每条微批的 loss 除以 128，然后累积。相对按当前实际行数做平均的梯度缩放如下。梯度裁剪与 Adam 会进一步影响实际参数更新。

| 实跑 | 第 1 步每卡行数 | 第 1 步系数 | 第 2 步每卡行数 | 第 2 步系数 |
| --- | ---: | ---: | ---: | ---: |
| GiGPO 4B 去空白（过滤版） | 67 / 67 / 67 / 67 | 0.52344 | 58 / 58 / 58 / 58 | 0.45313 |
| GiGPO 4B 关卸载（过滤版） | 68 / 68 / 68 / 68 | 0.53125 | 64 / 64 / 64 / 64 | 0.50000 |
| GiGPO 9B 仅优化器卸载（过滤版） | 83 / 83 / 83 / 83 | 0.64844 | 66 / 66 / 66 / 66 | 0.51563（反向中断） |

原默认 352 行若进入更新，按代码会是 88 行/卡、0.68750。该次在旧策略重算时中断。缩放公式保持原样。

## CW 4B 的反向显存

已完整导出的关卸载批中，最长轨迹为批内 48，去空白后 33,403 个有效 token，包括 835 个 prompt、28,803 个生成、3,765 个工具及边界 token。每次微批一条序列。其余两条失败行及调用栈在 [RMPAD](../RMPAD_NOW/FORMAL/REPORT.md) 和 FAST_FINAL 对应尝试中。

| 批内行 | 有效 token | 申请 GiB | 剩余 GiB | 训练进程 GiB | 检索进程 GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 | 28,857 | 13.35 | 7.91 | 60.55 | 9.96 |
| 80 | 30,323 | 14.03 | 6.02 | 62.95 | 9.46 |
| 48 | 33,403 | 15.45 | 1.21 | 67.76 | 9.46 |

调用栈定位到 actor 的 `loss.backward()`。申请量分别与这些有效长度对应的 BF16 全词表矩阵一致，错误栈未暴露具体梯度算子。早前另一次申请 20.30 GiB，剩 5.03 GiB，训练与检索分别占 63.39 和 9.98 GiB。按同一形状回推约 43.9k token，该次未保留逐微批张量。已有 CPU Flat 重试出现读超时，GPU 与 CPU 请求逐次计时已写入新驱动。GPU 分阶段方案保留 CPU 原索引，在采样前用原 FAISS 克隆参数恢复 GPU 索引，采样后释放 GPU 克隆。释放量与传输时间须以实测为准。

## GiGPO 9B 的显存阶段

| 过滤版方案 | 首步结束附近四卡 MiB | KV 恢复附近四卡 MiB | 明确故障阶段 |
| --- | --- | --- | --- |
| 原去空白 | 58,152 / 58,682 / 58,478 / 58,490 | 76,468 / 78,706 / 81,110 / 76,968 | 第二步 CUDA cuMem 恢复 |
| 全关卸载 | 58,308 / 58,552 / 58,350 / 58,826 | 78,612 / 81,118 / 80,924 / 79,438 | 第二步 CUDA cuMem 恢复 |
| 仅优化器卸载 | 32,948 / 32,502 / 32,746 / 32,406 | 64,780 / 64,334 / 64,578 / 64,238 | 后续 FLA 门控归一化反向 autotune OOM |

历史 GPU 采样只有设备总占用，表中数值不能拆成 FSDP 和 vLLM。优化器卸载后可观察到恢复前后的占用差及第二步成功开始，明确缓存恢复压力是前一处故障。第二处 FLA 故障在旧策略 Δlogp 0.01304 / 0.08100 通过之后，卡 2 峰值附近 81,004 MiB。 `free_cache_engine=false` 为实际配置，当前版本的 FSDP–vLLM 包装仍在 rollout 退出时调用 `sleep(level=1)`。 `vllm_rollout_spmd.py:249–263,398–408` 的旧式显式开关仅用于 vLLM 0.5.4 / 0.6.3。新的诊断按张量存储和 vLLM CuMem 分配标签逐卡记账，采样端显存对照结束后再试原生解析下的参数与优化器共同卸载。

## 分块投影原型（待确认接入）

保留单序列去空白、位置轴和原有 token 归属。原型从同一份隐藏状态按行分块，逐块做 `lm_head → temperature → logprob`，反向重算当前块。正式更新路径尚未接入该原型。

CPU BF16 夹具的词表为 248,320，155 个有效目标。Δlogp 均值 / P95 / 最大为 6.15e-09 / 0 / 9.54e-07，loss 相对差 3.61e-07，grad norm 相对差 1.18e-05，梯度余弦 0.999999806。65,536 行的 BF16 全词表输出约 30.31 GiB，256 行块约 121.25 MiB。这是单一张量的大小，完整更新的 GPU 峰值和真实 rollout 的检查 A 另需配对实测。

[CPU 原型数据](PROOF/STREAMED_LOGIT_CPU.json) 与 [程序](CODE/streamed_lm_head.py) 可逐项核对。
