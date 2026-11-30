# 170__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [56351] 尽管被迫坐在轮椅上并需要呼吸机帮助，克里斯托弗·里夫积极参与支持残障儿童和截瘫患者的运动，并在参议院小组委员会作证。（关于 克里斯托弗·里夫；c6+；直接）
- 处理：E1@1 采纳；排除 Alan Alda（His polio occurred in 1943, which does not match the required 1950s timeframe.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, not in the 1950s.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
- 处理：排除 Alan Alda（His polio case was in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 The Waltons（Only a vague match; it does not satisfy the other specific conditions (actor’s 1950s injury, writer’s hospital background, etc.).；依据 条件 c2 c5 c3 c4 c6；理由看不出）
- 答案链：—（相连：The Waltons[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：the actor who suffered and survived the injury in the 1950s
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] Amanda Redman 向剧作家 Dan Sefton 提议了酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E2@4 [26356] Amanda Redman 向剧作家 Dan Sefton 提议了烧伤情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [26356] 编剧 Dan Sefton 曾是一名受过训练的医生。（关于 Dan Sefton；c5+；直接）
  - E4@4 [33125] 角色 Jyoti 遭受了可怕的酸袭击并要应对烧伤。（关于 Jyoti；c1+；直接）
  - E5@4 [33125] Amanda Redman 因曾受烧伤而参与相关慈善工作。（关于 Amanda Redman；c6+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 采纳；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s, so she does not satisfy the 1950s injury requirement.；依据 条件 c2；理由不成立）
- 答案链：—（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4,E2@4) c4 ○ c5 ✔(E3@4) c6 ✔(E5@4) A ○
- 机制：有进展、放过线索。档位 有进展

## #5
- 想查：Amanda Redman｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在1958年遭受并幸存了烧伤。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：Amanda Redman（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E2@5) c3 ✔(E1@4,E2@4) c4 ✔(E1@5) c5 ✔(E3@4) c6 ✔(E5@4) A ✔(E1@4,E1@5,E2@4,E2@5,E5@4)
- 机制：有进展、追已排除、重复核实。档位 有进展

## #6
- 想查：The Good Karma Hospital｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E4@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Season 3[A]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E1@4,E2@4) c4 ✔(E1@5) c5 ✔(E3@4) c6 ✔(E5@4) A ○
- 机制：有进展、改正、信念后核实。档位 有进展

## #7
- 想查：Jyoti｜A（限定：episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Season 3[A]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E1@4,E2@4) c4 ✔(E1@5) c5 ✔(E3@4) c6 ✔(E5@4) A ○
- 机制：自加限定、信念后核实。档位 跑偏

