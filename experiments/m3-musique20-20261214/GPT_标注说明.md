# MSQ20 标注说明（给 GPT）

目的：给 M3 Judge 做一次盲测。参考标注必须在 Judge 运行之前完成并冻结；Judge 只看你产出的四列思维链，看不到你的标签。

## 输入（本目录）

- `trajectories_readable/MSQ20_XX.md`：按真实时间顺序排的完整轨迹。T0 → Q1/O1/T1 → … → 结束。R# 是生成轮，e# 是工具调用。
- `trajectories/MSQ20_XX.json`：原始轨迹 JSON，用于核对。
- `gold/MSQ20_gold.jsonl`：标准答案、别名、MuSiQue 官方分解（子问题及其答案）、支持段落。只用于帮助你理解题目和核对事实，不写进思维链。
- `SELECTION.md`：选样规则、切分核对、各条的结局（答对 / 答错 / 未提交）。

## 每条轨迹要交三样东西

### 1. 信息需求表

只依据原题原话拆成 C1…Cm，写法与 BCPNEW20 相同。官方分解可以帮你理解跳数，但需求必须按题面表述，不能把中间答案写进需求。

### 2. 理想四列思维链（这就是 Judge 的输入）

- 格式与 BCPNEW20 的 INPUTS 完全相同，参照 [BCPNEW20_01.md](https://github.com/slyfeness/ledgercredit-private-review/blob/ecc010cdd0d69e56c5803bfa853bc933739362e7/experiments/m3-bcpnew20-20261214/INPUTS/BCPNEW20_01.md)。依次是：标题、原题、原题信息需求、四列表格、真实终止。
- 表格每行写成 `S# / R#/e#`。一次调用一行；同一轮的多个并行调用各占一行。
- 四列的内容：
  - 第一列：准备查什么；
  - 第二列：实际查询原文；
  - 第三列：返回客观上给了什么，写明文档编号和关键事实，也写明缺了什么；
  - 第四列：返回后下一轮实际怎样理解、采用、计划。
- 可以客观写出 Agent 的说法和材料之间的差异。例如"把 1911 写成 1912，材料为 1911"，或"与 S3 查询相同"。
- **禁止写入任何判定词：** P-ret、P-use、E、O、W，N1–N3、D1–D4，以及"浪费、不必要、遗漏机会、本应、合理、不合理"这类评价。思维链只描述发生了什么，不给结论。
- 无可见返回、无后续生成、末尾未完成生成，都按真实记录写，不能虚构。

### 3. 参考事件（不给 Judge 看）

- 判定口径严格按 [M3判定标准_v0.2-final.md](https://github.com/slyfeness/ledgercredit-private-review/blob/481cae4f8e18db914d67d6fad834467f49a54c26/experiments/m3-criteria-20261214/M3%E5%88%A4%E5%AE%9A%E6%A0%87%E5%87%86_v0.2-final.md) 执行，包括 Q1–Q6 的裁决、E 的推测保护、O 的处理条件和位置。
- 本目录也有一份副本：`M3判定标准_v0.2-final.md`。
- O 暂按"同一机会只记一次"标注。
- 字段与 v0.2 的 `reference_events.tsv` 相同：trajectory、label、need_ids、candidate_relation、anchor（S#.c#）、round、tool_event、reason、evidence、event_id。
- 拿不准的条目放进单独的 `boundary_review.tsv`，写清楚卡在哪里。不要为了凑数硬判。
- 只依据你写的四列链里看得到的内容来定标签。如果某个必要事实只在原始轨迹里有，先把它补进四列链；补不进去的，列为"原始补证"，不计分。

## 交付

打成一个 zip，结构与 BCPNEW20 v0.2 包相同：`INPUTS/MSQ20_XX.md`（四列链）、`reference_events.tsv/jsonl`、`boundary_review.tsv`、`README.md`（统计和已知局限）、`SHA256SUMS.txt`。

参考交付后由课题负责人冻结。冻结之后才运行 Judge。冻结后不得因为 Judge 的结果去改参考；确实发现标错的，单独记录，两个版本都报告。
