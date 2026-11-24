# 170__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c6（限定：disability, polio, spinal）；未知｜c5；计划不符
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：排除 Alan Alda（受伤时间不是1950年代；依据 条件 c2；理由成立）；排除 Christopher Reeve（受伤时间不是1950年代；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、计划不符。档位 有进展

## #2
- 想查：Alan Alda｜c2 c3 c4 c6（限定：polio, 1943）；计划不符
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：自加限定、追已排除、计划不符。档位 跑偏

## #3
- 想查：未知｜c2 c3 c4 c6（限定：polio）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c2 c3 c4 c6（限定：polio）；未知｜A（限定：episode）
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [26356] 编剧丹·塞夫顿（Dan Sefton）曾在医院工作，是受过训练的医生。（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 采纳；排除 Amanda Redman（受伤年份不是1950年代；依据 题外；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：Amanda Redman的烧伤发生在1960年代而不是1950年代
- 机制：有进展、自加限定、放过线索、无据断言。档位 有进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 c6（限定：Amanda Redman, Good Karma Hospital, burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在 1958 年的童年事故中被烫伤，约占全身 75%，当时她只有 18 个月大。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：Was pronounced clinically dead
- 机制：有进展、自加限定、追已排除、无据断言。档位 有进展

## #6
- 想查：未知｜A（限定：3, episode, acid, burns）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：Good Karma Hospital Season 3（相连：Good Karma Hospital Season 3[c1]、Good Karma Hospital Season 3[]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E2@5) c3 ○ c4 ✔(E1@5) c5 ✔(E1@4) c6 ○ A ○
- 机制：原地打转、自加限定、改正、信念后核实。档位 跑偏

## #7
- 想查：未知｜c1（限定：3, episode, Jyoti, acid, burns）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：Good Karma Hospital Season 3（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E2@5) c3 ○ c4 ✔(E1@5) c5 ✔(E1@4) c6 ○ A ○
- 机制：自加限定、改正、信念后核实。档位 跑偏

