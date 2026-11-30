# 170__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c6；未知｜c5；未知｜c1 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：排除 Alan Alda（受伤年份不符（1943）；依据 条件 c2；理由成立）；排除 Christopher Reeve（受伤年份不符（1995）；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Alan Alda｜c1 c2 c3 c4 c5；计划不符
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（受伤年份不符（1943）；依据 条件 c2；理由成立）
- 答案链：The Waltons
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：这可能是关于电视剧《The Waltons》
- 机制：有进展、追已排除、无据断言、计划不符。档位 有进展

## #3
- 想查：未知｜c2 c3 c4 c6
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：The Waltons
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c2 c3 c4 c6
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [26356] Amanda Redman 在 18 个月大时被烫伤，导致全身烧伤。（关于 Amanda Redman；c2+；推断）
  - E2@4 [33125] Amanda Redman 向编剧 Dan Sefton 提出酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] Amanda Redman 参与与烧伤受害者相关的慈善工作。（关于 Amanda Redman；c6+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；排除 Amanda Redman（受伤年份不符（1960年代）；依据 条件 c2；理由成立）
- 答案链：The Good Karma Hospital（相连：Dan Sefton[c5]、Amanda Redman[c2 c3 c6]）
- 状态：c1 ○ c2 ✔(E1@4) c3 ✔(E2@4) c4 ○ c5 ○ c6 ✔(E3@4) A ○
- 机制：有进展。档位 有进展

## #5
- 想查：Amanda Redman｜c4 c2；The Good Karma Hospital｜A c1
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是《The Good Karma Hospital》的副制片人。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在 1958 年的 Boxing Day 因被热汤烫伤，导致全身 75% 烧伤。（关于 Amanda Redman；c2+；直接）
  - E3@5 [38607] Amanda Redman 在 18 个月大时被烫伤，导致全身 75% 烧伤。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 没理会
- 答案链：The Good Karma Hospital（相连：Dan Sefton[c5]、Amanda Redman[c2 c3 c4 c6]）
- 状态：c1 ○ c2 ✔(E1@4,E2@5) c3 ✔(E2@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ○
- 无据断言：Amanda Redman 在事故中被宣告临床死亡
- 机制：有进展、重复核实、放过线索、漏采证据、改正、无据断言。档位 有进展

## #6
- 想查：未知｜c1 A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Dan Sefton[c5]、Amanda Redman[c2 c3 c4 c6]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@4,E2@5) c3 ✔(E2@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ○
- 机制：原地打转、改正、信念后核实。档位 无进展

## #7
- 想查：未知｜c1 A
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：E3@5 现在采纳
- 答案链：The Good Karma Hospital（相连：Dan Sefton[c5]、Amanda Redman[c2 c3 c4 c6]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@4,E2@5,E3@5) c3 ✔(E2@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ○
- 机制：原地打转、改正、信念后核实。档位 无进展

