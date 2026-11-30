# 通用性试验：用 v16.2 的建链流程跑 SAGE（7 条轨迹，两遍）

## 这轮做什么（先说人话）

v16.2 的建链流程在 BC-Plus 上已经接近理想效果。这一轮看它换到 SAGE 题目上还行不行。SAGE 是多跳题，轨迹里除了搜索，还有打开文档（open），而且常常返回为空。

流程和 v16.2 相同，只是全部从头跑：

1. **Q0 拆条件：** 每条轨迹一次，用 v13.1 的提示词。
2. **T 查询目标：** 每步一次。
3. **D 读返回：** 每篇新文档一次。手头没有 SAGE 的标准答案，所以用不给答案的 D。
4. **Q 窄问题，加程序记账：** 每步一次，`mode="query"`。
5. **V 理由核对：** 每次带理由的放弃一次。

**只采集 Judge 的回答和程序的输出，打分和分析由本公主来做。**

## 0. 约束

- 只用 SAGE 训练用的这 7 条轨迹（输入已经准备在 `INPUTS_SAGE_v16.internal.json`，取自桌面三数据集 zip 里的 SAGE 部分）。这一轮没有任何调用放正确答案。
- 只使用现有的 gpt-oss-120b 服务，不停、不重启，并发不超过平时的水平；其他 GPU 任务不动。
- `reference/` 和 `INPUTS_SAGE_v16.internal.json` 只读。输入和结果里都有真实轨迹，只能进私有分支。
- 结果推私有分支 `review/chain-generality-v16-20261126`，推送前先确认仓库是私有的；不推公开仓库，不推 main，不开 PR，旧提交 `709a6b44` 不要动。
- 先跑 `sha256sum -c SHA256SUMS`，通过再开始。

## 1. Judge 客户端

沿用 v16.2 的客户端：只要回答能被 `json.loads` 解析成 dict，就原样返回；不做字段检查。设置为 medium、temperature 0、seed 2026112004、`response_format` 为 json_object，截断就重跑一次。日志同前几轮。

## 2. 跑法

```python
import json, ledger_v162 as L
R = "reference"
P = {k: open(f"{R}/prompt_v16_{k}.txt", encoding="utf-8").read() for k in ("T", "D", "V")}
P["Q"] = open(f"{R}/prompt_v162_Q.txt", encoding="utf-8").read()
Q0 = open(f"{R}/prompt_v131_Q0.txt", encoding="utf-8").read()
I = json.load(open("INPUTS_SAGE_v16.internal.json", encoding="utf-8"))

# 1) Q0：每条轨迹只跑一次，a、b 两遍共用同一份条件清单
#    用户消息：{"题目原文": I[q]["question"]}；把返回的 conditions 填进 I[q]["conditions"]
#    Q0 未判就重跑一次；还不行，这条轨迹记为跳过，并在回报里写出来
# 2) 每一遍（a、b）：
T = L.run_targets(I[q], judge, P)
D, Dcalls = L.run_docs(I[q], T, judge, P)          # 不给答案
chain = L.run_chain(I[q], T, D, judge, P, mode="query")
```

- 轨迹：`PILOT200_BATCH01__MS200_108`、`SAGE_EXISTING_BATCH02__SAGEE_0036`、`SAGE_EXISTING_BATCH02__SAGEE_0234`、`SAGE_NEW1000_BATCH03__SAGEN_0091`、`SAGE_EXISTING_BATCH02__SAGEE_0487`、`SAGE_NEW1000_BATCH03__SAGEN_0162`、`SAGE_EXISTING_BATCH02__SAGEE_0077`，共 59 步。
- 同一条轨迹内按步号顺序跑；`run_docs` 里的各篇文档、不同轨迹、不同遍之间可以并行。
- 调用量：Q0 7 次；每遍 T 59 + D 300 + Q 59，再加 V；两遍合计约 850 次。

## 3. 存储（都在 `results_sage/` 下）

- `Q0/<轨迹>.json`：Q0 的返回和回执；
- `T/<轨迹>/{a,b}.json`、`D/<轨迹>/{a,b}.json`：`run_targets` 和 `run_docs` 的返回；
- `CHAIN/<轨迹>/{a,b}.jsonl`：`run_chain` 返回的列表，每步一行；
- 各目录下的 `{a,b}.calls.jsonl`：调用日志。

## 4. 顺便帮本公主找几样东西（只找、只复制，不调用 Judge）

下一步要用到下面这些数据，本地都没有。请在集群和已有目录里找，找到就复制到本目录的 `found/` 下，并一起推到上面的私有分支。

- **规则：** 只找已经存在的文件，不从网上下载新数据；不碰任何测试集；这些文件只进私有分支。找不到的，写清楚找过哪些位置。

1. **SAGE 的标准答案**
   - 这 7 条轨迹的标准答案。轨迹的原始路径前缀是 `/persist_data/home/weiyu/lanyi/projects/新实验/outputs/MUSIQUE_SAGE_200_Pilot/...`，按 `pilot_id` 或样本号（例如 `SAGE_EXISTING_BATCH02::SAGEE_0036`）对应。
   - 如果能找到桌面 zip 里全部 100 条 SAGE 轨迹的答案，也一起拿。
   - 写成 `found/GOLD_SAGE.internal.json`，格式为 `{轨迹名: [答案, 可接受的别名…]}`，并写明来源文件路径。
   - 同时说明 SAGE 的训练集和测试集是怎么划分的，以及这 7 条属于哪一部分。
2. **DeepSearch-World 的轨迹和答案**
   - 找我们以前跑过的 DeepSearch-World 轨迹（11 月 18 日前后用过）。要的是 Qwen3.5 的轨迹，带工具调用和返回，格式类似 BC-Plus 的 `trajectory.json`。
   - 回报里写明：路径、条数、模型、格式（顶层字段名）、训练和测试怎么划分。
   - 从**训练部分**挑 7 条轨迹，长短搭配，有交卷的、也有没交卷的，连同标准答案复制到 `found/DSW/`。
3. **删步标注 V31 的 FINAL_ANNOTATIONS**
   - 用户以前做过删步实验，标注在集群上，覆盖我们建链用的 44 条 BC-Plus 轨迹。
   - 找到后写明路径和格式，并把这 44 条的标注复制到 `found/V31/`。后面做反事实验证要用。

## 5. 回报（简短）

- 做完没有，用了多久；
- 每种 kind 的调用数、未判数、截断数；
- 第 4 节三样东西：各自找到没有、路径、条数；没找到的写出找过的位置；
- 私有分支的提交号；结果也在本目录 `results_sage/` 下放一份。
