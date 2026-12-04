# 基本框架输入契约 v1

所有 JSON 必须是有限数值，不接受 NaN/Infinity。坐标采用原生 Token，阶段 ID 从 1 起。

## native_batch.json

顶层 `policy_id, trajectories[]`。每条：

| 字段 | 约束 |
|---|---|
| `id / query_id / policy_id` | 稳定唯一轨迹 ID、分组问题 ID、采样策略 ID |
| `rounds[]` | 实际生成轮，1..H；没有生成就没有新单元 |
| `round.prompt_ids / completion_ids` | 原始整数 Token ID；不重新分词 |
| `round.vllm_logprobs` | 每个 completion token 的采样旧策略 logprob；字段沿用已有底座，demo 来源是本地 PyTorch |
| `round.text / answer / termination` | 原文；有正式提交才非空 answer；真实终止原因 |
| `round.calls[]` | `{id,name,arguments,returned,return_ids,delivered,doc_ids}`；同轮并行调用在同一步，完整参数和实际投喂状态保留 |
| `outcome` | `{correct:bool|null, submitted:bool, status:valid|unknown|infrastructure_failure}`；未知不计为失败 |
| `on_policy / policy_state_sha256` | 训练要求 True 与实际采样参数状态摘要；历史回放可以缺失，更新必须拒绝 |

`build_trace` 生成 `stages`、`layout`。最大精确前缀段沿用 `native_turn_layout`；上下文不连续时保留独立段，不能强行拼接或重算位置。每步 `start/end` 为合并轴半开区间；工具观察占上下文位置但 mask=0。返回后的空末尾不产生占位 Stage。

## semantic_input.json

与轨迹严格同序的列表。每条：

- `trajectory_id, query_id` 必须与对应轨迹精确绑定，禁止仅依赖列表位置。
- `source: mock | replay | live`，以及可选生产方/提示词版本；相同题目 `needs` 必须逐字段相同。
- 生产输入必须包含 `stage_verification[]: {stage_id,event_review:"complete",state_review:"complete"}`，恰好覆盖每个真实阶段，明确区分已核验无事件和缺失模型输出；生产配置拒绝 mock。
- `needs[]: {id,text,question_quote}`：原题需求，非空且 ID 唯一；动态中间需求另留 `dynamic_needs` 并关联原需求，不能增加预算。
- `rows[]: {stage_id,reason,target,evidence,understanding}`：可读四列；M4 不根据 prose 算分。
- `facts[]: {id,need_id,candidate_id,arrival_stage,quote}`。`source=tool` 默认；题目已给信息可用 `source=question, arrival_stage=0, quote={field:"question",text:原题逐字引用}` 支持确认，不能领取工具取证份额。纯内部推导的证明适配器待上游输入确定，当前显式拒绝，不冒充已支持。
- `quote: {stage_id,field:generation|return,call_id?,text}`：逐字引用，return 必须实际投喂；采用不能提前到证据到达的生成之前。
- `events[]`：以下结构；全部事实核验和相关关系在 M3 或可靠人工记录完成后提供。
- `states[]: {stage_id,candidate_id,need_id?,h?,s?,excluded?}`：h/s 均为 bool，`s<=h`；未知请显式传 null，本版阻断效用计算而不当作 0。排除可独立于条件更新。

## 统一事件

公共字段 `id, behavior_id, kind:P|E|O|W, status:founded|unfounded|unknown, stage_id`。相关字段 `need_id,candidate_id,fact_ids,quote,diagnostic_labels`。

| 类型 | 附加字段 | 结算 |
|---|---|---|
| P | `phase:ret|use`；证据事实列表 | 获取必须有真实已投喂工具动作；确认按实际生成位置。跨候选共享需求级两份预算 |
| E | `independent, inherited_from?, damage` | 非独立继承不计；damage 仅为已核验 D_e 策略接口，不能未经校准接受 Judge 价格 |
| O | `opportunity_id, available_stage, later_adopted?, budget` | 一机会一生成位置最多一次；几何衰减；迟到采用保护；同一机会预算不能改变 |
| W | `unnecessary, protected, call_ids?, gen_spans?` | 确认不必要才计。scoped_tokens 用生成局部半开区间与真实子调用 ID 的并集 |

E/O 共因依赖 `behavior_id` 去重，若同一时点同时标 E/O，确定性保留 E；跨步延续错误由 `inherited_from` 标识。P 和 W 不强行互斥。事件未知保留审计但不支付；确认状态未知则阻断效用，需要上游明确处理。

`validate_semantics` 是生产评分入口必经的语义接口校验器（原题引文、证据绑定与可见时间）。M4 的 `settle` 是确定性结算内核，可独立用于纯数值样例。程序能核对来源和结构，但不会声称逐字引文通过等于语义判断正确。

## M4–M7 产物

- `M4`: 分步 P/E/O/W、π/r、事件存在标记 presence（与数值大小独立）、current snapshots、progress、已支付预算及事件 audit。
- `M5`: Y/N/J/W、效用各项与 U；`Ahat` 留一优势。
- `M6`: roles、原/新优势、每步迁移份额、route、capacity hits、discarded、weighted conservation error。
- `token_advantages`: 与原生 merged completion axis 对齐，observations 全 0；同时保留独立 response mask。
- `input_binding / trajectory_ids`: 评分结果绑定完整有序原生输入；进入更新前重新构造坐标并核对缓存 layout/stages，避免缓存 logprob 或 action offset 被改写。
- `UPDATE.json`: 真实损失、梯度范数、实际优化器步数、原/新参数摘要、概率偏差、保存状态。采样旧策略与 reference policy 分开。

可选 live-provider 每次请求记录完整 request key、实际模型/采样配置和返回；replay 以完整请求内容哈希精确匹配。输出来源不可更名混用。本版不提供成熟真实 M2/M3 提示词，等待下一轮合适输入。
