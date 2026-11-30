# 170__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [74337] Alda 在 1943 年感染了小儿麻痹症，未在 1950 年代受伤。（关于 Alan Alda；c2−；直接）
  - E2@1 [56351] Reeve 成立了 Reeve 基金会并积极参与帮助脊髓损伤患者的宣传与活动。（关于 Christopher Reeve；c6+；直接）
- 处理：E1@1 采纳；E2@1 采纳；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, not in the 1950s.；依据 条件 c2；理由成立）
- 答案链：—（相连：Alan Alda[c2 c3 c4]、writer with hospital experience[c5]、TV series with injury storyline[c1]）
- 状态：c1 ○ c2 ✘(E1@1) c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：未知｜A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（His polio case was in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #3
- 想查：未知｜A（限定：polio）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜A（限定：polio）
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125 / 26356] Amanda Redman 向编剧 Dan Sefton 提出了酸袭击情节的构思。（关于 Amanda Redman；c3+；直接）
  - E2@4 [33125] 角色 Jyoti 在剧中遭受了酸性攻击。（关于 Jyoti；c1+；直接）
  - E3@4 [26356] 编剧 Dan Sefton 之前受过医生训练，曾在医院工作。（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 采纳；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s, so she does not meet the 1950s injury requirement.；依据 条件 c2；理由看不出）
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ c5 ✔(E3@4) c6 ○ A ○
- 无据断言：她在 1960 年代初期遭受了烧伤。
- 机制：有进展、自加限定、无据断言。档位 有进展

## #5
- 想查：Amanda Redman｜c1 c2 c3 c4 c5 c6 A（限定：burns；acid attack）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [38607] Amanda Redman在1958年被汤烫伤，烧伤了全身75%。（关于 Amanda Redman；c2+；直接）
  - E2@5 [38607] Amanda Redman回忆起1958年圣诞节的烫伤事故。（关于 Amanda Redman；c2+；直接）
  - E3@5 [48603] Redman因18个月大时的烫伤事故导致左臂留下严重疤痕。（关于 Amanda Redman；c2+；直接）
  - E4@5 [80759] Amanda Redman是《The Good Karma Hospital》第3季第4集的副制片人。（关于 Amanda Redman；c4+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 没理会；E4@5 采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、acid attack storyline[c1]、Season 3[A]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E1@5,E2@5) c3 ✔(E1@4) c4 ✔(E4@5) c5 ✔(E3@4) c6 ○ A ○
- 机制：有进展、自加限定、追已排除、重复核实、放过线索、漏采证据。档位 有进展

## #6
- 想查：Amanda Redman｜A（限定：episode）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E2@4 现在采纳；E3@5 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Season 3[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、acid attack storyline[c1]）
- 状态：c1 ✔(E2@4) c2 ✔(E1@5,E2@5,E3@5) c3 ✔(E1@4) c4 ✔(E4@5) c5 ✔(E3@4) c6 ○ A ○
- 机制：有进展、自加限定、追已排除、改正、信念后核实。档位 有进展

## #7
- 想查：The Good Karma Hospital｜A（限定：episode Jyoti acid attack burns）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]、Season 3[c1]、acid attack storyline[c1]）
- 状态：c1 ✔(E2@4) c2 ✔(E1@5,E2@5,E3@5) c3 ✔(E1@4) c4 ✔(E4@5) c5 ✔(E3@4) c6 ○ A ○
- 机制：自加限定、信念后核实。档位 跑偏

