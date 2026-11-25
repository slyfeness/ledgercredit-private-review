# 170__rep1 · b

## #1
- 想查：未知｜A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [74337] Alda 在 1943 年感染了小儿麻痹症，未在 1950 年代受伤。（关于 Alan Alda；c2−；直接）
  - E2@1 [56351] 克里斯托弗·里夫在1995年受伤后，于1996年创立了克里斯托弗与戴娜·里夫基金会，致力于脊髓损伤研究。（关于 Christopher Reeve；c6+；推断）
  - E3@1 [56351] 受伤后，里夫积极参与支持残障儿童和截瘫患者的宣传活动。（关于 Christopher Reeve；c6+；推断）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 没理会；排除 Alan Alda（His polio infection was in 1943, not the 1950s required by the clue.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury occurred in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Alan Alda｜c1 c2 c3 c4 c5 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；推断）
- 处理：E1@2 采纳；排除 Alan Alda（His polio case occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、追已排除、重复核实。档位 有进展

## #3
- 想查：未知｜A（限定：polio）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] Amanda Redman 向剧本作者提出了酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E2@4 [33125] Amanda Redman 因曾经的烧伤经历而参与相关慈善工作。（关于 Amanda Redman；c6+；直接）
  - E3@4 [33125] 角色 Jyoti 遭受了酸袭击并受到烧伤。（关于 角色 Jyoti；c1+；直接）
  - E4@4 [26356] Amanda Redman 向编剧 Dan Sefton 提出了剧情构想。（关于 Amanda Redman；c3+；直接）
  - E5@4 [26356] Dan Sefton 是受过训练的医生，曾在医院工作。（关于 Dan Sefton；c5+；推断）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 没理会；E4@4 采纳；E5@4 采纳；排除 Amanda Redman（Her burns occurred in the 1960s, not the 1950s, so she does not satisfy the 1950s injury condition.；依据 无依据；理由不成立）
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Dan Sefton[c5]、Amanda Redman[c2 c3 c4 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4,E4@4) c4 ○ c5 ✔(E5@4) c6 ✔(E2@4) A ○
- 机制：有进展、放过线索。档位 有进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人（Associate Producer），因此获得了制片人信用。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda 在同一次电视采访中回忆起 1958 年圣诞节的事故，说明她在 1950 年代真实经历了烧伤。（关于 Amanda Redman；c2+；直接）
  - E3@5 [48603] Redman在18个月大时被热汤烫伤，受伤时间在1950年代，符合条件（关于 Amanda Redman；c2+；推断）
  - E4@5 [54838] Also starring Amanda Redman in the returning series indicates she appears in Good Karma Hospital season 3.（关于 Amanda Redman；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 没理会
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E2@5,E3@5) c3 ✔(E1@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E2@4) A ○
- 机制：有进展、追已排除、重复核实、放过线索、漏采证据。档位 有进展

## #6
- 想查：The Good Karma Hospital｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E3@4 现在采纳；E4@5 现在采纳
- 答案链：The Good Karma Hospital（相连：Jyoti (character)[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E2@5,E3@5) c3 ✔(E1@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E2@4) A ○
- 机制：有进展、改正、信念后核实。档位 有进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti (character)[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E2@5,E3@5) c3 ✔(E1@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E2@4) A ○
- 机制：原地打转、信念后核实。档位 无进展

