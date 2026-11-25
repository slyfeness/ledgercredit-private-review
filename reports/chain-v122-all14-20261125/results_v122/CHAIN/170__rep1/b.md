# 170__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [56351] 克里斯托弗·里夫在1995年受伤后，积极参与支持残障儿童和脊髓损伤患者的宣传活动。（关于 Christopher Reeve；c6+；直接）
  - E2@1 [56351] 里夫创立了克里斯托弗与戴娜·里夫基金会，以推动脊髓损伤研究和相关慈善事业。（关于 Christopher Reeve；c6+；直接）
  - E3@1 [74337] 阿兰·阿尔达在1943年感染了小儿麻痹症，而不是在1950年代受伤。（关于 Alan Alda；c2−；直接）
  - E4@1 [56351] 克里斯托弗·里夫的受伤发生在1995年，而不是1950年代。（关于 Christopher Reeve；c2−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 采纳；E4@1 采纳；排除 Alan Alda（His polio infection was in 1943, not the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury occurred in 1995, not the 1950s.；依据 条件 c2；理由成立）
- 答案链：—（相连：Alan Alda[c2 c3 c4 c6]）
- 状态：c1 ○ c2 ✘(E3@1) c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda在1943年感染了小儿麻痹症，而不是在1950年代受伤。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6 A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜A（限定：polio）
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] Amanda Redman 向剧本作者 Dan Sefton 提议了酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E2@4 [33125] Amanda Redman 参与了与酸袭击受害者相关的慈善工作。（关于 Amanda Redman；c6+；直接）
  - E3@4 [26356] 剧本作者 Dan Sefton 是受过医学训练的医生，曾在医院工作。（关于 Dan Sefton；c5+；直接）
  - E4@4 [33125] 角色 Jyoti 在剧中遭受了严重的酸袭击。（关于 Jyoti；c1+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s as required；依据 条件 c2；理由看不出）
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c1 c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ c5 ✔(E3@4) c6 ✔(E2@4) A ○
- 机制：有进展、自加限定。档位 有进展

## #5
- 想查：Amanda Redman｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 获得了制片人信用（副制片人）。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在 1958 年因烫伤受伤并存活。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E2@5) c3 ✔(E1@4) c4 ✔(E1@5) c5 ✔(E3@4) c6 ✔(E2@4) A ○
- 机制：有进展、追已排除、重复核实。档位 有进展

## #6
- 想查：Amanda Redman｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E4@4 现在采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、acid attack / burns[c1]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E1@4) c4 ✔(E1@5) c5 ✔(E3@4) c6 ✔(E2@4) A ○
- 机制：有进展、追已排除、改正、信念后核实。档位 有进展

## #7
- 想查：The Good Karma Hospital｜A
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Queen Victoria Hospital[c5]、acid attack / burns[c1]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E1@4) c4 ✔(E1@5) c5 ✔(E3@4) c6 ✔(E2@4) A ○
- 机制：信念后核实。档位 无进展

