# v16.3：投票提稳定 + 三个数据集 + 删步对照（四组轨迹，两遍）

## 这轮做什么（先说人话）

v16.2 的建链流程在 BC-Plus 上已经追平理想效果，在 SAGE 上也基本能用。还剩三件事：

1. **两遍不够稳**（SAGE 上尤其明显）。波动主要来自 T（查询目标）和 Q（窄问题）这两步。所以这一轮 T 和 Q 每次都问 3 遍，取多数。
2. **换数据集还能不能用。** SAGE 这次给答案重跑，并新加 DeepSearch-World（DSW）。
3. **信号对训练到底有没有用。** 在 26 条有删步标注（V31）的 BC-Plus 轨迹上建链。之后本公主会对照：链上判成“贡献”的步骤，删掉以后是不是更容易答错。

程序部分（`reference/ledger_v163.py`）还加了 SAGE 上发现问题后的三个修正：
- 自加设定按词过滤；
- 中间对象（桥接实体）也能被确认；
- 只凭记忆的确认，不会挡住后面有证据的确认。

**只采集 Judge 的回答和程序的输出，打分和分析由本公主来做。**

## 0. 约束

- 只用训练用的轨迹，166 道 BC-Plus 测试题、SAGE 评测分片、DSW 的 377 道预留评测题都不碰。
- 正确答案只进 DG 调用（`ledger_v163.py` 已经这样实现，不要改）。
- 只使用现有的 gpt-oss-120b 服务，不停、不重启，并发不超过平时的水平；其他 GPU 任务不动。
- `reference/`、`INPUTS_v163.internal.json`、`GOLD_v163.internal.json` 只读。后两个文件和所有结果里都有真实轨迹或答案，只能进私有分支。
- 结果推私有分支 `review/chain-v163-20261126`，推送前先确认仓库是私有的；不推公开仓库，不推 main，不开 PR，旧提交 `709a6b44` 不要动。
- 先跑 `sha256sum -c SHA256SUMS` 和 `python reference/test_v163.py`，两项都通过再开始。

## 1. Judge 客户端（这次多一个参数 `sample`）

基础客户端的签名改成 `judge(kind, system_text, user_obj, sample=0)`：

| sample | 温度 | seed（a 遍） | seed（b 遍） |
|---|---|---|---|
| 0 | 0 | 2026112004 | 2026112004 |
| 1、2 | 0.7 | 2026112004 + sample | 2026112004 + 10 + sample |

其余同 v16.2：
- medium，`response_format` 为 json_object，截断就重跑一次；
- 只要回答能被 `json.loads` 解析成 dict，就原样返回，不做字段检查；解析失败返回 `None`；
- 每次调用记一行日志：kind、sample、user 原文、模型原始输出、是否解析成功、回执。

然后用程序自带的投票包装：`vj = L.make_voting_judge(judge, n=3)`。T 和 Q 会自动问 3 遍并取多数，其他 kind 只问一遍（sample 0）。**下面所有调用都用 `vj`，只有 Q0 直接用 `judge`。**

## 2. 输入

`INPUTS_v163.internal.json` 的结构是 `{组: {轨迹: 输入}}`，`GOLD_v163.internal.json` 的结构是 `{组: {轨迹: 答案}}`。

| 组 | 轨迹 | 步数 | 新文档 | 说明 |
|---|---|---|---|---|
| BCP10 | 10 | 106 | 270 | 本公主的 10 条理想链；**不重跑 D**，复用 v16 的 DG 结果 |
| SAGE7 | 7 | 59 | 300 | 条件已经填好（上一轮的 Q0）；这次读返回改用 DG |
| DSW7 | 7 | 74 | 206 | `conditions` 为 null，需要先跑 Q0 |
| V31 | 26 | 324 | 748 | 有删步标注的 BC-Plus 轨迹；条件来自 v13.1 的 Q0 |

## 3. 跑法

```python
import json, ledger_v163 as L
V16 = "C:/Users/24413/.codex/chain-v16-20261126"
P = L.load_prompts("reference")
I = json.load(open("INPUTS_v163.internal.json", encoding="utf-8"))
G = json.load(open("GOLD_v163.internal.json", encoding="utf-8"))
vj = L.make_voting_judge(judge, n=3)

# DSW7 先跑 Q0：每条轨迹一次，a、b 两遍共用同一份条件
#   用户消息 {"题目原文": I["DSW7"][q]["question"]}，sample=0
#   把返回的 conditions 填进 I["DSW7"][q]["conditions"]；未判就重跑一次，还不行就跳过并在回报里写出
# 然后每组、每条轨迹、每一遍（a、b）：
inp = I[s][q]
T = L.run_targets(inp, vj, P)
if s == "BCP10":
    _, D = L.load_v16_shared(f"{V16}/results_v16", q, v, gold_docs=True)     # 复用 v16 同一遍的 DG
else:
    D, Dcalls = L.run_docs(inp, T, vj, P, use_gold=True, gold=G[s][q])
chain = L.run_chain(inp, T, D, vj, P, mode="query", gold=G[s][q])
```

- 同一条轨迹内按步号顺序跑。不同组、不同轨迹、不同遍之间可以并行；`run_docs` 里的各篇文档也可以并行。
- 调用量：每遍 T 约 1,700 次、Q 约 1,700 次（都是 3 次投票之后的总数）、DG 约 1,250 次，再加 V；两遍合计约 9,500 次，外加 Q0 7 次。
- 如果服务吞吐不够，**先跑 BCP10 和 SAGE7**，并在回报里说明；V31 和 DSW7 可以后跑。

## 4. 存储（都在 `results_v163/<组>/<轨迹>/` 下）

- `T_{a,b}.json`：`run_targets` 的返回；
- `D_{a,b}.json`：`run_docs` 的返回（BCP10 没有）；
- `CHAIN_{a,b}.jsonl`：`run_chain` 返回的列表，每步一行；
- `calls_{a,b}.jsonl`：调用日志（每个 sample 一行）；
- DSW7 另存 `Q0.json`。

## 5. 回报（简短）

- 做完没有，用了多久；没跑完的组写出来；
- 每组、每种 kind 的调用数、未判数、截断数；
- 投票里没有过半数的次数（T 的 `_low_conf` 为 true，Q 的 `_low_conf_bet` 为 true），按组统计；
- 私有分支的提交号；结果也在本目录 `results_v163/` 下放一份。
