# 170__rep1 · a

## #1
- 想查：未知｜A（限定：polio；spinal injury；disability）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [81066] 在一次导致脊髓受伤的马摔事故后，克里斯托弗·里夫致力于倡导和研究相关慈善事业。（关于 Christopher Reeve；c6+；推断）
  - E2@1 [74337] Alan Alda 在 1943 年患上小儿麻痹症。（关于 Alan Alda；c2−；推断）
  - E3@1 [56351] Christopher Reeve在1995年因马术事故导致颈部以下瘫痪，而不是在1950年代受伤。（关于 Christopher Reeve；c2−；直接）
  - E4@1 [56351] Reeve因受伤创立了Christopher & Dana Reeve基金会，并积极参与支持残障儿童和脊髓损伤患者的活动。（关于 Christopher Reeve；c6+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳；E4@1 没理会；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染小儿麻痹症，未在 1950 年代受伤。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（His polio case occurred in 1943, which does not match the 1950s timeframe required by the clue.；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1]、polio[c1 c2 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #3
- 想查：Alan Alda｜c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：追已排除、重复核实。档位 无进展

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] 该剧第三季将包含酸袭击情节，角色因酸袭击受伤。（关于 The Good Karma Hospital；c1+；直接）
  - E2@4 [33125] Amanda Redman 向编剧 Dan Sefton 提议了酸袭击的剧情。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] 因曾在童年遭受烧伤，Redman 参与了相关慈善工作并进行宣传。（关于 Amanda Redman；c6+；直接）
  - E4@4 [26356] Amanda Redman 向《The Good Karma Hospital》的创作者兼编剧 Dan Sefton 提出了燃烧情节的想法。（关于 Amanda Redman；c3+；直接）
  - E5@4 [26356] Dan Sefton 是受过医学训练的医生，曾在医院工作。（关于 Dan Sefton；c5+；直接）
  - E6@4 [50246] 在《Soul Purpose》一集中，Angel 被寄生恶魔攻击，导致受伤。（关于 Angel；c1+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳；E6@4 没理会；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s, so she does not satisfy the 1950s injury requirement；依据 条件 c2；理由不成立）
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ✔(E1@4) c2 ○ c3 ✔(E2@4,E4@4) c4 ○ c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E1@4)
- 机制：有进展、放过线索。档位 有进展

## #5
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 获得了制片人（副制片人）信用。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman在1958年因烫伤事故受伤并存活，符合演员在1950年代遭受并存活同类伤害的条件。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E1@4)
- 机制：有进展。档位 有进展

## #6
- 想查：The Good Karma Hospital｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti (character)[c1]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E1@4)
- 机制：已够还查。档位 无进展（两遍不一致，低置信）

## #7
- 想查：Jyoti (character)｜c1 c2 c3 c4 c5 c6 A
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti (character)[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E1@4)
- 机制：已够还查。档位 无进展

