# DEVIATION_TABLE

|方法|项目|上游固定版本|本轮|原因|证据|
|---|---|---|---|---|---|
|CW-GRPO|Judge 采样|[CW 7c149aef 第 136 行](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/workers/reward_manager/llm_judge.py#L130-L137) 指定 `temperature=0.0`|用户最终决定保留温度 0。CW Judge 继续使用本地 Qwen3.8-27B 开思考，沿用 D 解析及原重试规则。客户端只指定 `temperature=0.0`，不覆盖 top_p、top_k 或其他采样参数。|900 份同输入首答对照中，温度 0 与 Qwen 推荐参数组（温度 1.0）的解析率分别为 864/900（96.00%）和 850/900（94.44%），未闭合思考 1 和 4 份，四批评分跨度合计 1,443.73 和 1,542.68 秒。推荐组更慢，未采用。两组调度和缓存条件不同，耗时差不能单独归因于温度。|[首答对照](THREE_9B/JUDGE_TEMP.md) · [字节核验](THREE_9B/CW_TRANSPORT.json)|
|GiGPO|adjust_batch|逻辑微批 16 / 32 / 32，四卡将补到 128 的倍数|物理微批全为 1，仅补到 4 的倍数。原版 copy，复制行参与归一化和梯度|官方脚本按大批次设计，我们 16×8 下逐字照搬会改变有效梯度尺度和重复样本占比；用户 12-17 定照官方设置下的实际效果|[上游](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/agent_system/multi_turn_rollout/utils.py#L86) · [接入](code/gi_adapter.py)|
|GiGPO|梯度累积分母|每卡 128 行 mini 上限，16 行一组，固定除以 8|按原顺序每 16 行一个虚拟组，除以 ceil(本卡当前 mini 行数/16)，尾组参与|官方脚本按大批次设计，我们 16×8 下逐字照搬会改变有效梯度尺度和重复样本占比；用户 12-17 定照官方设置下的实际效果|[上游](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/verl/workers/actor/dp_actor.py#L374) · [两种分母验证](GIGPO_EFFECT_CPU.json)|
|CW-GRPO|变长评分元数据|ray_trainer.py:1226 直接 np.array(v)|只给 judge_results 一维 object 容器，逐行赋原列表|NumPy 2.2.6 遇到每行前缀轮数不同会抛异常。原始值和顺序不变|[重排用例](CW_METADATA_CPU.json) · [补丁](CW_METADATA.patch)|
|CW-GRPO|Judge|上游外部模型|本地 Qwen3.8-27B 临时 TP2，原本地服务显存比例 0.90 调至 0.78|用户指定本地 Judge，留出同卡的 GPU Flat 空间。可能改变判分|[实际计数](BENCH-01-projection-CW-GRPO-4B.json)|
|EG-GRPO|结局与运行失败|附录 F 结局由 Judge 判定，未明确 JSON 或格式解析重试上限|本地 Judge，首发失败后最多重试 3 次，仍失败则剔除。保留行、响应掩码及损失权重置零|用户指定。统计和 loss 分母均排除失败行，单样本结局按 CW 约定，三级回退不足 2 条时该步优势为 0|[补丁](EG_OUTCOME.patch) · [用例](EG_CPU.json)|
|EG-GRPO|证据|真实证据匹配和 search / visit|PLACEHOLDER 证据，只有 search，暂不启用证据 Judge|用户限定流程验证，不能作为完整论文复现或正式比较|[接口](code/eg_outcome.py)|
|EG-GRPO|检查 A|采样分布与重算对照|保留 top_p=0.95、top_k=20、presence_penalty=1.1|logprob 对照失败，未更新。没有改参数或放宽阈值|[中断读数](EG_STOP.json)|
|GiGPO|旧策略与行平衡|verl-agent 重算并使用缓存的 old_log_probs，按序列长度均衡|实测保留该逻辑，未走 CW 单 mini 的 detach 替代路径|同一个旧策略，不能用当前策略冒充历史值。迁移后 4B、9B 各两步检查 A，当前 [检查 B](MASK_B/REPORT.md) 覆盖 9B 227951.2519 两步。迁移后 4B 仅有运行凭据，旧 V1 单列|[代码对照](OLD_POLICY.md) · [补丁](GI_ENGINE.patch)|
|CW-GRPO|Judge 客户端分段 D|gpt-oss-120b|Judge 模型由 gpt-oss-120b 换成 Qwen3.8-27B 开思考；为避免服务端把 trace 中引用的 <think> 误当成思考边界，改为在客户端按 Judge 自身的思考结束标记切分，提示词和 JSON 解析规则不变|分段与重试可能影响实际得分，不改奖励公式|[同回复逐次验证](CW_D_COMPAT/PAIRED.json)|
|EG-GRPO|结局 Judge 客户端分段 D|附录 F 判分|与 CW 共用不分段的临时服务和客户端闭标签候选规则，候选由 EG 原版 correct 标签解析器验证|不改变结局提示词、失败重试与剔除规则，未启用证据 Judge|[客户端验证](CW_D_COMPAT/TESTS.json)|
|CW-GRPO|Judge 恢复时机|上游首次解析成功即返回，共至多 3 次尝试|D 在每次原始回复到达后立即分段，先取首个可解析评分，合法双零也接受。请求失败或当次无可用评分才按上游重试，三次均失败才回落双零|避免服务分段丢失导致本可用的首次评分被后续生成替代。提示词、解析规则、奖励公式和重试上限不变。A/C 回放少调用 46 次，3 份评分不同，其中 2 份乘积变化|[恢复时机核对](CW_JUDGE_TIMING/REPORT.md)|
|EG-GRPO|结局与证据 Judge 的思考模式|[论文附录 D](https://arxiv.org/html/2610.25269v1#A4) 为 Qwen-Flash，[官方默认关思考](https://help.aliyun.com/zh/model-studio/deep-thinking)，论文未说明是否改过开关|Qwen3.8-27B 关思考，并发 32，无读取超时。无闭标签直接解析全文，保留 D。CW 仍开思考|用户决定。证据匹配开关之间是否支持一致 90.2%，开思考两次 96.5%（并发不同）。关思考少判支持 22 项，反向 3 项。835.25 → 198.94 秒。证据仍仅作占位验证|[变更与重放](EG_JUDGE_OFF/REPORT.md)|
|GiGPO|提示与超限处理|原版 4,096 + left，每步生成 512 token|55,536 + error，上下文 65,536 减每步 10,000，预处理前超限立即停。官方原生解析和 `json.dumps` 保持不变|用户定“照实际效果”，保留完整题面。未找到原版实际截断率，不能断言从未截断。此前诊断重放 128 条第二轮提示中 2 条超过 4,096，4,943 来自思考段长搜索块，9,629 来自卡纳达文文档 Unicode 转义膨胀。两条左截都会删掉题目|[诊断](GI_PROMPT_DIAG/REPORT.md) · [文档长度](GI_PROMPT_DIAG/RETRIEVAL.md) · [实测](GI_55536/REPORT.md)|
|GiGPO|轮次计时|上游环境复用 meta_info，CW worker 新增每轮 timing，第二轮合并时报同名冲突|每轮计时单独落盘，其他字段保持原合并检查|跨框架兼容，不改采样与训练张量。CPU 复现后重跑一次，两步检查 A 通过|[补丁](GI_55536/TIMING.patch) · [计时](GI_55536/TIMERS.json)|
