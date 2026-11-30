# 170__rep1 · a

## #1
- 想查：未知｜c2 c3 c4 c6；未知｜c5
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：排除 Alan Alda（受伤年份不是 1950 年代；依据 条件 c2；理由成立）；排除 Christopher Reeve（受伤年份不是 1950 年代；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Alan Alda｜c2 c3 c4 c5
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（polio年份不在1950年代；依据 条件 c2；理由成立）
- 答案链：The Waltons
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：可能是电视剧《The Waltons》
- 机制：有进展、追已排除、无据断言。档位 有进展

## #3
- 想查：未知｜c2 c3 c4 c6；未知｜c5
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
- 处理：排除 Amanda Redman（出生年份导致受伤时间不在1950年代；依据 题外；理由成立）
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 c6；The Good Karma Hospital｜A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [38607] Amanda Redman在1958年圣诞节（1950年代）因烫伤事故受伤。（关于 Amanda Redman；c2+；直接）
  - E2@5 [38607] Amanda Redman在《The Good Karma Hospital》第四季中饰演Lydia Fonseca。（关于 Amanda Redman；A+；直接）
  - E3@5 [80759] Amanda Redman在《The Good Karma Hospital》第三季第4集担任副制片人（Associate Producer），获得制片人信用。（关于 Amanda Redman；c4+；直接）
  - E4@5 [48603] Amanda Redman在《The Good Karma Hospital》中饰演Dr. Lydia Fonseca（2017–2022）。（关于 Amanda Redman；无条件；直接）
- 处理：E1@5 采纳；E2@5 没理会；E3@5 采纳；E4@5 没理会
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@5) c3 ○ c4 ✔(E3@5) c5 ○ c6 ○ A ○
- 机制：有进展、放过线索、漏采证据、改正。档位 有进展

## #6
- 想查：未知｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@5) c3 ○ c4 ✔(E3@5) c5 ○ c6 ○ A ○
- 机制：改正、信念后核实。档位 无进展

## #7
- 想查：未知｜c1
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：E2@5 现在采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@5) c3 ○ c4 ✔(E3@5) c5 ○ c6 ○ A ○
- 机制：有进展、改正、信念后核实。档位 有进展

