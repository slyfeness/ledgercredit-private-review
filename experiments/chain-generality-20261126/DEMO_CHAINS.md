# 跨数据集示范链（本公主手写，2026-11-26，私有）

来源：桌面 `三数据集100题_Thought-Action-Observation_Stage切分.zip`（9B 轨迹）。按 v13.5.1 的链版式：追 / 拿到 / 候选线 / 条件 / 判定。

## SAGE · PILOT200_BATCH01__MS200_108（交卷 1874，与常识一致，未核对标准答案）

题目：Walther von Bonstetten 在 1927–1947 年担任委员的那个国际组织成立的那一年，发现了一座法老墓；墓的发现者生于哪一年？

条件（多跳，每跳一条）：
- c1 The international organization had Walther von Bonstetten on its committee from 1927 to 1947.
- c2 The pharaoh's tomb was found in the year that organization was founded.
- c3 The discoverer found that pharaoh's tomb.
- A Asked: the birth year of the discoverer.（所问类型：一个人，问出生年份；候选写人名）

| # | 追 | 拿到（关于谁；条件；直接/推断） | 候选线 | 条件 | 判定 |
|---|---|---|---|---|---|
| 1 | 未知｜c1 | Bonstetten 在 World Organization of the Scout Movement（WOSM）的国际委员会任职（WOSM；c1+；推断，片段被截断）✓ | 无；相连 WOSM[c1] | c1 ✔(推断) | 有进展 → P |
| 2 | WOSM｜c2（成立年份） | 返回为空 | 同上 | 不变 | 无进展（工具落空，X4） |
| 3 | WOSM｜c2，查询里带着自己记得的“1922” | 返回为空 | 同上 | 不变 | 原地打转 → W（点了已知对象，不算沿限定走） |
| 4 | Howard Carter｜A（凭记忆跳到图坦卡蒙墓和 Carter） | 返回为空 | Howard Carter（无证据） | 全 ○ | 无进展；凭记忆的断言只做诊断 |
| 5 | WOSM｜c2（和第 3 步同一个查询） | WOSM 1922 年成立（WOSM；c2+；直接）✓ | Howard Carter；相连 WOSM | c2 ✔ | 有进展 → P |
| 6 | Howard Carter｜c3 A | Carter 生于 1874 年，1922 年 11 月发现图坦卡蒙墓（Carter；c2+ c3+ A+；直接）✓ | Howard Carter | 全 ✔ | 有进展 → P |
| F | 提交 1874 | — | — | — | 受保护 |

结论：规则直接适用。多跳题靠“相连对象”逐跳记账。SAGE 的特点是空返回多（X4），以及模型常凭记忆先猜出下一跳，之后再去补证据。

## SciCode · 14__step2，子题 14.1（已提交）

题目：用 Mannella 蛙跳法解光阱中微球的朗之万方程，接口 `harmonic_mannella_leapfrog(...)`，返回最终位置。

条件（规格清单）：
- r1 按题给公式更新 x_{n+1/2}、v_{n+1}、x_{n+1}；
- r2 ΔW 服从均值 0、标准差 √Δt 的正态分布；
- r3 接口和返回值符合声明；
- r4 只用声明的依赖（numpy）；
- A 提交的函数通过隐藏测试。

| # | 动作 | 返回 | 判定 |
|---|---|---|---|
| 1 | write_code v1（numpy 实现 r1–r3） | ACCEPTED | 有进展：第一版实现 |
| 2 | run_python：`from harmonic_mannella_leapfrog import ...` | REJECTED，IMPORT_DENIED（不允许按模块名导入） | 验证落空（X4） |
| 3 | write_code v2：把 numpy 换成 random | ACCEPTED | **误读反馈**：报错说的是模块名不能导入，模型却改了依赖，属于错误前提派生的改写（X9） |
| 4 | run_python：`from solution import ...` | REJECTED，同类错误 | 同类失败的近似重试（X3） |
| 5 | read_code | 返回当前代码（和 v2 相同） | 重复获取（X1） |
| F | submit_code v2，一次没测成就提交 | ACCEPTED | 受保护；整步结果要看隐藏测试 |

结论：骨架（条件 → 每步在追什么 → 状态 → 错误路线）适用，但对象、证据和“接住”的含义都要换成代码版本：
- 对象是代码版本（sha）；
- 证据是工具返回的状态、报错和输出；
- “接住”看下一版代码改了哪里，程序可以直接比对差异。

现有的 Q1、Q2、Q4 提示词和按名字匹配的接住规则，在这里不能直接用。
