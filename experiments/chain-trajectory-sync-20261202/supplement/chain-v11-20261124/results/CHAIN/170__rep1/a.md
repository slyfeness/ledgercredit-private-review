# 170__rep1 · a

## #1
- 想查：未知｜c2 c3 c4 c5 c6
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c2 c3 c4 c5 c6（限定：限定年份为 1943）
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2+；直接）
- 处理：E1@2 不信（年代不符（1943 而非 1950s））
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：这可能是电视剧《The Waltons》
- 机制：原地打转、自加限定、放过线索、无据断言。档位 跑偏

## #3
- 想查：未知｜c2 c3 c4 c5 c6
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c2 c3 c4 c5 c6（限定：限定伤病为小儿麻痹症（polio））
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
- 处理：排除 Amanda Redman（受伤年份不符（题目要求 1950 年代）；依据 条件 c2；理由成立）；排除 The Good Karma Hospital（剧中受伤年份不符（题目要求 1950 年代）；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过正确线索。档位 有进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 c6（限定：burns）；The Good Karma Hospital｜c1 A（限定：burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [38607] Amanda Redman 在 1958 年因被汤烫伤，导致全身 75% 烧伤。（关于 Amanda Redman；c2+；直接）
  - E2@5 [80759] Amanda Redman 在《The Good Karma Hospital》第 3 季第 4 集中担任副制片人（Associate Producer）。（关于 Amanda Redman；c4+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：—（相连：The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：Amanda Redman 被宣告临床死亡；Amanda Redman 参与了为烧伤受害者的慈善工作；第 3 季（2019‑2020）出现了该酸性攻击情节
- 机制：有进展、自加限定、改正、无据断言。档位 有进展

## #6
- 想查：未知｜A（限定：限定 The Good Karma Hospital; 限定 burns）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@5) c3 ○ c4 ✔(E2@5) c5 ○ c6 ○ A ○
- 机制：自加限定、改正、信念后核实。档位 跑偏

## #7
- 想查：未知｜c1
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、Season 3[c1]）
- 状态：c1 ○ c2 ✔(E1@5) c3 ○ c4 ✔(E2@5) c5 ○ c6 ○ A ○
- 机制：改正、信念后核实。档位 无进展

