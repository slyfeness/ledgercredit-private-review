# 170__rep1 · a

## #1
- 想查：未知｜c2 c3 c4（限定：polio 或 spinal）；计划不符
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：自加限定、计划不符。档位 跑偏

## #2
- 想查：未知｜c2 c3 c4（限定：Alan Alda, polio, 1943）；未知｜c5；计划不符
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 不信（年份不符）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：这可能是电视剧《The Waltons》
- 机制：原地打转、自加限定、放过线索、无据断言、计划不符。档位 跑偏

## #3
- 想查：未知｜c2 c3 c4 c6（限定：polio, charity）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c2 c3 c4 c6（限定：polio）；未知｜c5；未知｜A（限定：episode）；计划不符
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [26356] 编剧丹·塞夫顿（Dan Sefton）曾受过医学训练，是一名医生。（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 采纳；排除 Amanda Redman (actor)（受伤时间不在 1950 年代；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、计划不符。档位 有进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 c6（限定：burns）；Good Karma Hospital｜c1 A（限定：burns, Good Karma Hospital）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [38607] Amanda Redman 在 18 个月大时被汤烫伤，导致 75% 身体面积的烧伤。（关于 Amanda Redman；c2+；直接）
  - E2@5 [38607] 导致 Amanda Redman 烧伤的事故发生在 1958 年的圣诞节（Boxing Day）。（关于 Amanda Redman；c2+；直接）
  - E3@5 [80759] Amanda Redman 在《The Good Karma Hospital》第 3 季第 4 集（#3.4）中被列为副制片人（Associate Producer）。（关于 Amanda Redman；c4+；直接）
  - E4@5 [54838] 《The Good Karma Hospital》第三季于 2020 年 3 月 15 日首播。（关于 Good Karma Hospital；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳
- 答案链：—（相连：Good Karma Hospital[c1]、Amanda Redman (actor)[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@5,E2@5) c3 ○ c4 ✔(E3@5) c5 ✔(E1@4) c6 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展

## #6
- 想查：未知｜A（限定：3, episode, acid, burns）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：Good Karma Hospital（相连：Good Karma Hospital[c1]、Amanda Redman (actor)[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@5,E2@5) c3 ○ c4 ✔(E3@5) c5 ✔(E1@4) c6 ○ A ✔(E4@5)
- 机制：原地打转、自加限定、改正、信念后核实。档位 跑偏

## #7
- 想查：未知｜（没问）（限定：episode, Jyoti, acid, burns）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：Good Karma Hospital（相连：Good Karma Hospital[c1]、Jyoti[c1]、Amanda Redman (actor)[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@5,E2@5) c3 ○ c4 ✔(E3@5) c5 ✔(E1@4) c6 ○ A ✔(E4@5)
- 机制：查没问的、自加限定、改正、信念后核实。档位 冗余

