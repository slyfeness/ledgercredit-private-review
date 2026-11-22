# SAGE SAGEN_0376/S010 · 四支续跑复核

原终态 C。四支 C/C/C/C，属 A。旧后续 R11 引用 U 打开的 wiki25:645742，提交 1805。切点前 R9 的 /tool_events/8/exact_result 已有同一条授校训证据。G 为 Based on，未给出候选、年份或文档。

| 续跑 | 首处实质分歧及证据 | 工作与结果 | 归因 |
|---|---|---|---|
| R1 | /tool_events/0/call 的 call_recovered_r10_1 直接 submit_answer。/rounds/0/new_reasoning 先引用 “In 1805, Emperor Napoléon I transferred the school” | 使用已有证据，思考中仍核对年份和学校，省去 open，C | 无 U 缺失所致分歧 |
| R2 | /tool_events/0/call/arguments/query 先搜 l'Art et la Science + 学校 + 1805。/rounds/0/new_reasoning 说 “but the question asks about” 该法语表述 | 把前文猜测误作题目要求。第二项操作以相同 doc_id、offset、limit 重做 U 的 open，另查一次再交卷，C | 第一处分歧是误读题意，目标年份仍在 P |
| R3 | /tool_events/0/call 直接 submit_answer。/rounds/0/new_reasoning “the snippet text in the result shows” 后引用校训 | 法语措辞疑虑未触发额外调用，C | 无 U 缺失所致分歧 |
| R4 | /tool_events/0/call 直接 submit_answer。/rounds/0/new_reasoning “the year 1805 and the fact that Napoleon gave the motto are clear” | 区分文档排版残缺与年份，C | 无 U 缺失所致分歧 |

归因于 U 缺失 0/4，未达到阈值。唯一结论 **随机或说不清**。三支直接用前文材料，另一支重做了原 open，保留 Stage 级合并判定的不确定性。前文已返回目标年份是可识别线索（类别 b 的证据，原 /tool_events/8/exact_result）。本例仍观察到对法语校训猜测的反复核对，额外核对未改变年份答案。

| 成本 | 原切点后 | R1 | R2 | R3 | R4 |
|---|---:|---:|---:|---:|---:|
| 生成 token | 875 | 778 | 2495 | 882 | 888 |
| Prompt token | 64418 | 32024 | 148253 | 32024 | 32024 |
| Search | 0 | 0 | 2 | 0 | 0 |
| Open | 1 | 0 | 1 | 0 | 0 |
| Submit | 1 | 1 | 1 | 1 | 1 |
| Actor | 2 | 1 | 4 | 1 | 1 |

U = 375，U 之后的原后续 Z = 500，四支生成均值 = 1260.75。指定公式 U + 均值 − Z = 1135.75 token，归一 0.361014。同切点实际节省 U + Z − 均值 = −385.75 token，归一 −0.122616。G 两 token 在 prompt。平均增加集中在 R2。

原始轨迹和续跑副本

- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/SAGE_original.json · SHA-256 d0beee9b7a280f3672689d41f21019d439319264b1190d40f99346e6458b7388
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/SAGE_map.json · SHA-256 fbd2acd75e587f29ac906db617a5ed8a1fab955ab23e6b8de927149efcc92ec0
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/SAGE_r1.json · SHA-256 882782bfd3bbf9a4feed7eb3abd0fb0d82e8bb2fd57cccc2486bf6dc4d49b0fb
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/SAGE_r2.json · SHA-256 0d832cc853d2a3ef1717dd7b07e5c8ffa747b85ec0a8df50844851e314f465b8
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/SAGE_r3.json · SHA-256 8f8e0a332afc47b91c5f375f08ec3b1624d54c59b0cec1846d9c85abf02239a0
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/SAGE_r4.json · SHA-256 f0f7c873143e472bd4946faf5c4c5d3f5e38095f11eb07b97f03f2985744af59
