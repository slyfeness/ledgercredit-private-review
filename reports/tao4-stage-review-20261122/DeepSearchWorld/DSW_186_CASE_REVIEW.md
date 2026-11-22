# dsw_test_186/S010 四支续跑审阅

原 C，四支 N，B 类。原 R10/R9 是一个换词循环中的两步。两次返回都没有具体树种与菲律宾的关联。原 R11 实际改搜 Artocarpus endemic island，采用种名层级；随后 R12 打开 Artocarpus montanus，R13 写出 “is endemic to southern and central Vietnam” 并查证，最后给出越南中南部。R6 /tool_events/5/exact_result 在删除之前已经返回过 Artocarpus montanus 这个名称。R10 返回中无该树名。

| 续跑 | 首次实质分歧和原文位置 | 其后及终态 | 归因 |
|---|---|---|---|
| R1 | 首搜不锁定菲律宾及科名，/tool_events/0/call 的 chatcmpl-tool-b32f409400a1f0f1 搜 “endemic tree species Southeast Asia island” | 又转回菲律宾，后搜 Artocarpus；第 5、6、7 次调用已有 montanus 返回而未打开，打开的是 sericicarpus。第 10 次又回菲律宾与桑科一同搜索。N | 没有丢失的 U 独有信息，未证实归因 |
| R2 | /tool_events/0/call chatcmpl-tool-ab7d9575b164eded 搜 “Artocarpus altilis endemic Philippines”，返回亦含 montanus | 试 Borneo/Sundaland 及多个种名，后打开 sericicarpus，再逼近 Luzon，未用 montanus 判断。N | 首次更换种名，不是补回 U 的查询材料 |
| R3 | /tool_events/0/call chatcmpl-tool-84bc9f56ff0ef391 搜 “Philippines endemic plant species”，宽到不限科 | 转到印尼并两次 open 生物多样性文档；第 7 次调用返回两个 Artocarpus 候选，实际下一步打开菲律宾介绍，再继续泛搜。N | 首次更换搜索限定，无证据关联 U 独有产物 |
| R4 | /tool_events/0/call chatcmpl-tool-ac27bba012315025 搜 “Philippines endemic species tree”，仍先按地区筛选 | 多次只换查询表述。例如 /tool_events/4/call → /tool_events/5/call 的查询为 “Philippines endemic tree species endemic” → “Philippine endemic tree species tree”。泛搜循环延续，未转真实树种核验。N | 同一循环延续，不计被重做，未证实归因 |

0/4 可归因。唯一结论 **随机或说不清**。可以确认原路径改变搜索粒度后使用了种名；续跑有时候也缩小到具体树种，但并未打开 montanus，恰有三个分支再次收到该种名。这支持“题目条件已经返回”和“具体结果被采用”是不同状态。不能说一次重复泛搜是原采纳的必要原因，也不能把 B 类变化直接认定为必要。R4 支持“循环中的单步”，R2 检查了不同树种的反例不能算一个连续重复过程。G Let me 未引入对象。

| 成本 | 原切点后 | R1 | R2 | R3 | R4 |
|---|---:|---:|---:|---:|---:|
| 生成 token | 1384 | 1453 | 1459 | 1076 | 1230 |
| Prompt token | 66005 | 88816 | 87748 | 115441 | 87910 |
| Search/Open | 5/3 | 10/1 | 10/1 | 8/3 | 11/0 |
| Actor | 9 | 12 | 12 | 12 | 12 |

U 158，Z 1226，均值 1304.5。指定公式 236.5 / 0.075175，实际节省 79.5 / 0.025270，前者均为 raw token，斜线后为 /3146。各分支搜索与累积 prompt 均增加，平均生成 token 略下降仍不能判总体节省。

原始数据副本与 SHA-256

- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/DSW_186_original.json · d581644d401e7b68137c6f1d5a839c55fb88f6b30e5ffb7950e96739273c4fa6
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/DSW_186_map.json · 17a8efaf9928fa4e20efdb5b0e11660962b5e5c799512ac0410c47b3e082a5be
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/DSW_186_r1.json · 88e2a219e396f16b35e830fe2b84c48a619cf52a6aa7bc4be26f5dc5339d6613
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/DSW_186_r2.json · 63907ba56d61c5497ccd2416af8cd8d85d850d24413d41b49bca3d958e4e839d
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/DSW_186_r3.json · a72804cebc02261ebaaa9afb19d08b0c98e964c1550654f455105ebeb058a546
- C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/TAO4_MECHANISM_A_B_S_20261122/DSW_186_r4.json · 7207be77a17bf731598d99340554f8068f9469dca582373690fb77ca5ed5c94c
