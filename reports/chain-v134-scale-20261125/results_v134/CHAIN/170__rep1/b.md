# 170__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [56351] 克里斯托弗·里夫在 1995 年因马术事故导致颈部以下瘫痪后，积极参与支持残障儿童和脊髓损伤患者的宣传活动。（关于 克里斯托弗·里夫；c6+；直接）
- 处理：E1@1 采纳；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Alan Alda｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、追已排除。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] 在《The Good Karma Hospital》第三季中，角色 Jyoti 遭受酸性攻击。（关于 角色 Jyoti；c1+；直接）
  - E2@4 [33125] Amanda Redman 向剧本作者 Dan Sefton 提出了酸性攻击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] Amanda Redman 因曾经的烧伤经历而参与相关慈善工作。（关于 Amanda Redman；c6+；直接）
  - E4@4 [26356] 《The Good Karma Hospital》第三季将出现酸袭击情节，角色会受到伤害。（关于 《The Good Karma Hospital》；c1+；直接）
  - E5@4 [26356] Amanda Redman 向编剧 Dan Sefton 提议烧伤情节。（关于 Amanda Redman；c3+；直接）
  - E6@4 [26356] 编剧兼创作者 Dan Sefton 曾接受医学训练，曾在医院工作。（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 采纳；E6@4 采纳；排除 Amanda Redman（She was born in 1964, so her burn injury occurred in the 1960s, not the 1950s as required by the clue.；依据 条件 c2；理由成立）
- 答案链：《The Good Karma Hospital》（相连：《The Good Karma Hospital》[c1]、Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E6@4) c6 ✔(E3@4) A ○
- 机制：有进展、漏采证据。档位 有进展

## #5
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 获得了制片人职务（副制片人）。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman在1958年因烫伤受伤并存活。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E4@4 现在采纳
- 答案链：The Good Karma Hospital, Season 3（相连：《The Good Karma Hospital》[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ✔(E6@4) c6 ✔(E3@4) A ○
- 机制：有进展、改正。档位 有进展

## #6
- 想查：Amanda Redman｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E1@4 现在采纳
- 答案链：The Good Karma Hospital, Season 3（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、acid attack (burns)[c1 c2]、《The Good Karma Hospital》[c1]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ✔(E6@4) c6 ✔(E3@4) A ○
- 机制：有进展、改正、信念后核实。档位 有进展

## #7
- 想查：未知｜A（限定：episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital, Season 3（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、acid attack (burns)[c1 c2]、《The Good Karma Hospital》[c1]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ✔(E6@4) c6 ✔(E3@4) A ○
- 机制：原地打转、自加限定、信念后核实。档位 跑偏

