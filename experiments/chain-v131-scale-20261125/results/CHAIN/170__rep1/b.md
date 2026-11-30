# 170__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：polio；spinal injury；disability）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [74337] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
  - E2@1 [41035] 阿尔达在 1943 年感染了小儿麻痹症，未在 1950 年代受伤。（关于 Alan Alda；c2−；直接）
  - E3@1 [56351] Christopher Reeve 因其脊髓受伤而创立基金会并积极参与支持残障儿童和脊髓损伤患者的活动。（关于 Christopher Reeve；c6+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 没理会；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症，未在 1950 年代受过同类伤害。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 不信；排除 Alan Alda（His polio case occurred in 1943, not in the 1950s as required；依据 条件 c2；理由成立）
- 答案链：—（相连：The Waltons[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：polio[c1 c2 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] 在《The Good Karma Hospital》第三季中，角色 Jyoti 遭受酸性攻击并受伤。（关于 Jyoti；c1+；直接）
  - E2@4 [33125] Amanda Redman 向剧作家 Dan Sefton 提议了酸性攻击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] Amanda Redman 参与了针对烧伤受害者的慈善工作。（关于 Amanda Redman；c6+；直接）
  - E4@4 [26356] 演员阿曼达·雷德曼向编剧丹·塞夫顿提出了烧伤情节的创意。（关于 阿曼达·雷德曼；c3+；直接）
  - E5@4 [26356] 编剧兼创作者丹·塞夫顿曾接受医学训练，曾在医院工作。（关于 丹·塞夫顿；c5+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s as required.；依据 条件 c2；理由看不出）
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ○ c5 ○ c6 ✔(E3@4) A ○
- 机制：有进展、放过线索。档位 有进展

## #5
- 想查：Amanda Redman｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人（Associate Producer）。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman在1958年的烫伤事故中受伤并存活。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E1@4 现在采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E2@5) c3 ✔(E2@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ○
- 机制：有进展、追已排除、重复核实、改正。档位 有进展

## #6
- 想查：Amanda Redman｜c1 c2 c3 c4 c6 A（限定：acid attack, burns；season 3）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5) c3 ✔(E2@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ○
- 机制：原地打转、自加限定、追已排除、重复核实、信念后核实。档位 跑偏

## #7
- 想查：The Good Karma Hospital｜c1 A
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5) c3 ✔(E2@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ○
- 机制：信念后核实。档位 无进展

