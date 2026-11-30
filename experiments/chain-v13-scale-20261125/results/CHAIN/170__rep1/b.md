# 170__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c6（限定：polio spinal injury）；未知｜c5（限定：polio spinal injury）；未知｜c1 A（限定：polio spinal injury）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [98249] Don "Creesh" Hornsby 在 1950 年因小儿麻痹症（Polio）去世（关于 Don "Creesh" Hornsby；c2−；直接）
  - E2@1 [74337] Alan Alda 在 1943 年感染了脊髓小儿麻痹，满足了受伤的条件。（关于 Alan Alda；c2+；直接）
  - E3@1 [74337] Alan Alda 在 1943 年感染脊髓小儿麻痹，未满足条件中要求的 1950 年代受伤时间且未明确其是否存活。（关于 Alan Alda；c2−；推断）
  - E4@1 [41035] Alda 在 1943 年感染了小儿麻痹症，而不是在 1950 年代。（关于 Alan Alda；c2−；推断）
- 处理：E1@1 没理会；E2@1 采纳；E3@1 采纳；E4@1 采纳；排除 Alan Alda（His polio infection was in 1943, not the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury occurred in 1995, not the 1950s.；依据 条件 c2；理由成立）
- 答案链：—（相连：Alan Alda[c2 c3 c4]）
- 状态：c1 ○ c2 ✘(E3@1,E4@1) c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #2
- 想查：Alan Alda｜c1 c2 c4 c5 A（限定：1943）
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
- 处理：排除 Alan Alda（His polio infection occurred in 1943, not the 1950s as required by the conditions.；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：自加限定、追已排除、重复核实。档位 跑偏

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：polio）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
  - E1@3 [10546] 标题为《Run for Your Life》（关于 《Run for Your Life》；A+；直接）
  - E2@3 [10546] 该剧在进入第三季时（关于 《Run for Your Life》；A+；直接）
- 处理：E1@3 没理会；E2@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #4
- 想查：未知｜A（限定：polio）
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] 在《好因果医院》第三季中，角色 Jyoti 遭受了酸袭击。（关于 Jyoti；c1+；直接）
  - E2@4 [33125] Amanda Redman 向剧作家 Dan Sefton 提议了酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] 《好因果医院》第三季将包含 Redman 提出的情节。（关于 The Good Karma Hospital；A+；直接）
  - E4@4 [26356] Amanda Redman 在 18 个月大时被烫伤，导致全身烧伤（文中未提及具体年份）（关于 Amanda Redman；c2+；推断）
  - E5@4 [26356] Amanda Redman 向编剧 Dan Sefton 提议了烧伤情节。（关于 Amanda Redman；c3+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 没理会；E4@4 采纳；E5@4 采纳；排除 Amanda Redman（她的烧伤发生在1960年代而非1950年代；依据 条件 c2；理由不成立）
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E4@4) c3 ✔(E2@4,E5@4) c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过线索、漏采证据。档位 有进展

## #5
- 想查：The Good Karma Hospital｜c1 c2 c3 c4 c5 c6 A（限定：burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人（拥有制片人信用）（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在 1958 年因烫伤事故受伤并存活，且她是《The Good Karma Hospital》的演员。（关于 Amanda Redman；c2+；推断）
  - E3@5 [48603] Amanda Redman 在 1950 年代因被热汤烫伤而受伤并存活。（关于 Amanda Redman；c2+；推断）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E1@4 现在采纳；E3@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Season 3[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、acid attack[c1]、burns victims charity[c6]）
- 状态：c1 ○ c2 ✔(E2@5,E3@5,E4@4) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ○ c6 ○ A ✔(E3@4)
- 机制：有进展、自加限定、改正。档位 有进展

## #6
- 想查：The Good Karma Hospital｜A（限定：episode）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、The Good Karma Hospital[c1]、Season 3[c1]、acid attack[c1]、burns victims charity[c6]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5,E3@5,E4@4) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ○ c6 ○ A ✔(E3@4)
- 机制：原地打转、自加限定、重复核实、信念后核实。档位 冗余

## #7
- 想查：Jyoti｜c1 A（限定：episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]、Season 3[c1]、acid attack[c1]、burns victims charity[c6]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5,E3@5,E4@4) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ○ c6 ○ A ✔(E3@4)
- 机制：自加限定、重复核实、信念后核实。档位 跑偏

