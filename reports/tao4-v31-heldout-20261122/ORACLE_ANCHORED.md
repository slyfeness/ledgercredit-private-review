# oracle_anchored 是什么

这是续跑引擎的输入标记。`true` 表示 `guide_ids` 非空，在这一批中就是在第一个续跑请求上预填了**原轨迹下一 Stage 思考开头的两个原生 Token**。`false` 是没有预填的末段条件。这个字段不编码是否答对、是否注入了 Gold、是否已经完成调查或做了因果控制。

## 与标准答案的关系

- 冻结任务卡写明输入为旧轨迹切点前的真实 prompt 加下一段的两个原生 Token。实现中，`preflight.py` 取 `next_ids[start:start+2]`，校验它们逐字处于后继的原始 Thought 起点；`runner.py` 比对旧 prompt 的 SHA 后，把 `retained_ids + guide_ids` 接到该 prompt，上送首个模型请求；写出轨迹时用 `bool(stage['guide_ids'])` 赋值。各恢复版本的对应字段相同。
- 这个介入没有单独读取或附加评测标准答案。两 Token来自原模型未来的思考开头，因此在个别样本中仍可能碰巧给出未来方向、候选，甚至含答案字面。要看实际原文逐案判定。“Based on”“I found”虽不带事实，也可能促成收尾。
- 在新样本的证据文件中，对比引导来源的原 Thought 及 Token、切点前 Actor 可见消息、输入审计 SHA 与分支首轮实际 prompt 摘要。丢失输入审计或原件的样本按缺证列出。

实现定位均为同一批正式运行的服务器路径 `/persist_data/home/weiyu/lanyi/tao4_two_tokens_20261121/`。对应 `TASK_CARD.md:L1`、`preflight.py:L95–127`、`runner.py:L61–81,L283–285`。冻结配置 SHA `306ea3bdc0c03deee19410f3f4ea7acd965988baa05332fa9ff635015fc72204`。
