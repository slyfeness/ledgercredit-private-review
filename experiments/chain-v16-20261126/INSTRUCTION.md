# v16 小规模试验：把建链拆成几件小事交给 Judge，程序记账（10 条轨迹，两遍）

## 这轮做什么（先说人话）

v15 让 Judge 一口气写完一整行链，它做不到。本公主复盘了自己写理想链时的顺序，把它拆成几件小事，每件只交给 Judge 一个小问题。记住前面发生过什么（账本）、判断新旧、拼成一行链，都由程序做（`reference/ledger_v16.py`）。

| 小步 | 谁做 | 问什么 |
|---|---|---|
| T 查询目标 | Judge，每步一次 | 只看查询词：在找什么、和第几步同一个目标、有没有自加设定（逐字摘原话） |
| D 读返回 | Judge，每篇新文档一次 | 这篇文档里哪些句子和题目有关（逐字摘原句）。不看账本，所以多个方案可以共用同一份结果 |
| 想法变化，做法一：C（开放式） | Judge，每步一次 | 对照账本，读完返回后有哪些真正新的变化（逐字摘原话） |
| 想法变化，做法二：看下一次查询（Q） | 程序为主，Judge 每步一次 | 程序从**下一次查询**看出它往哪里走（转向新名字、回头查旧对象、不再查押着的对象、设定变了）。Judge 只回答几个窄问题：现在押谁、放下某个对象的原话、有没有注意到证据和押的对象对不上 |
| V 理由核对 | Judge，每次带理由的“放弃”一次 | 放弃的理由站不站得住 |
| 记账、拼链 | 程序 | 核对原话、按账本过滤“不是新的”、找没理会的信息、证据否定押着的对象时按下一次查询判断处理方式、更新账本，拼出“想做什么｜拿到什么｜转折” |

**这轮起允许 Judge 看正确答案。** 用户已同意：Judge 只在训练时打分，那时答案本来就已知。不过这一轮先只在 D 这一步给答案（DG），用来比较给与不给的差别。

四个方案：

| 方案 | T | D | 想法变化 |
|---|---|---|---|
| V16 | 共用 | D（不给答案） | C（开放式） |
| V16G | 共用 | DG（给答案） | C（开放式） |
| V16GQ | 共用 | DG（给答案，和 V16G 共用同一份） | Q（看下一次查询） |
| W2 | 对照组：一口气写完一行链，用 v15.1 的 W2 材料和提示词（v15.1 其余方案不跑） | | |

**只采集 Judge 的回答和程序的输出，打分和分析由本公主来做。**

## 0. 约束（同前几轮，答案那条按上面改）

- 只用训练题，166 道测试集不碰。
- 正确答案只能进 DG 调用（`ledger_v16.py` 已经这样实现，不要改）；其他任何调用都不放答案。程序自己可以用答案做核对（`missed_gold_docs`），那部分不进提示词。
- 只使用现有的 gpt-oss-120b 服务，不停、不重启，并发不超过平时的水平；其他 GPU 任务不动。
- `reference/`、`INPUTS_v16.internal.json`、`GOLD_v16.internal.json` 只读。后两个文件以及所有结果里都有真实轨迹或答案，只能进私有分支。
- 结果推私有分支 `review/chain-v16-20261126`，推送前先确认仓库是私有的；不推公开仓库，不推 main，不开 PR，旧提交 `709a6b44` 不要动。
- 先跑 `sha256sum -c SHA256SUMS` 和 `python reference/test_v16.py`，两项都通过再开始。

## 1. 你要写的部分：Judge 客户端

`ledger_v16.py` 会调用 `judge(kind, system_text, user_obj)`，你需要实现这个函数：

- `kind` 是 `T`、`D`、`DG`、`C`、`Q`、`V` 之一；`system_text` 是对应提示词的全文，由 `load_prompts("reference")` 读进来。
- 发送：system = `system_text`，user = `json.dumps(user_obj, ensure_ascii=False)`。
- 设置：medium、temperature 0、seed 2026112004、`response_format` 为 json_object；输出截断就重跑一次。
- 返回解析后的 dict；JSON 不合格或重跑后仍截断，返回 `None`（程序会当作未判处理）。
- 每次调用记一行日志：kind、user 原文、模型原始输出、是否解析成功，以及回执（耗时、token 数、finish_reason、是否重跑过）。日志写到下面第 3 节规定的 `.calls.jsonl` 里。

## 2. 跑法

对每条轨迹（205、18、853、270、301、183、405、202、342、1122，都是 `__rep1`）、每一遍（a、b）：

```python
import json, ledger_v16 as L
P = L.load_prompts("reference")
I = json.load(open("INPUTS_v16.internal.json", encoding="utf-8"))
G = json.load(open("GOLD_v16.internal.json", encoding="utf-8"))
T = L.run_targets(I[q], judge, P)                                   # 每遍一次，三个 V 方案共用
D, Dcalls = L.run_docs(I[q], T, judge, P)                           # 不给答案
DG, DGcalls = L.run_docs(I[q], T, judge, P, use_gold=True, gold=G[q])  # 给答案
v16   = L.run_chain(I[q], T, D,  judge, P, mode="open",  gold=G[q])
v16g  = L.run_chain(I[q], T, DG, judge, P, mode="open",  gold=G[q])
v16gq = L.run_chain(I[q], T, DG, judge, P, mode="query", gold=G[q])
```

- `run_targets` 和 `run_chain` 在同一条轨迹内必须按步号顺序跑（后面的步骤要用前面的结果）。`run_docs` 里的各篇文档可以并行。不同轨迹、不同遍、不同方案之间也可以并行。
- a、b 两遍各自从 `run_targets` 开始，什么都不共用。
- W2：用 `C:/Users/24413/.codex/chain-v151-20261126/` 里的 `reference/prompt_v151_W.txt`，以及 `INPUTS_v151.internal.json` 中的 `W2` 部分。每步一次，`user_content` 原样发送，跑两遍，设置同上。那个文件夹也是只读的。
- 调用量：每遍 T 106 + D 270 + DG 270 + C 212（两个开放式方案）+ Q 106，再加 V（估计几十次），约 970 次；两遍约 1,950 次；W2 再加 212 次。

## 3. 存储（都在 `results_v16/` 下）

- `T/<轨迹>__rep1/{a,b}.json`：`run_targets` 的返回；
- `D/<轨迹>__rep1/{a,b}.json` 和 `DG/...`：`run_docs` 返回的 `(facts, calls)`；
- `V16/<轨迹>__rep1/{a,b}.jsonl`、`V16G/...`、`V16GQ/...`：`run_chain` 返回的列表，每步一行，原样用 `json.dumps(..., ensure_ascii=False)` 写出；
- `W2/<轨迹>__rep1/{a,b}.jsonl`：每行包含 `step`、`user_content`、`parsed`、`passed` 和回执；
- 调用日志：T、D、DG 的调用分别记在对应目录下的 `{a,b}.calls.jsonl`；C、Q、V 的调用记在所属方案目录下的 `{a,b}.calls.jsonl`。

## 4. 回报（简短）

- 做完没有，用了多久；
- 每个方案、每种 kind 的调用数、未判数、截断数；
- 程序丢弃情况：每个方案里 `detail.dropped` 按原因统计的条数；D 和 DG 里因原话对不上被丢的条数（每个调用记录里 `returned` 减 `kept`）；
- 私有分支的提交号；结果也在本目录 `results_v16/` 下放一份。
