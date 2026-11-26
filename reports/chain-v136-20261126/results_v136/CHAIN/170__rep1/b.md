# 170__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
  - 拿到 E1@1 [81066] Christopher Reeve在1995年因马摔导致脊髓损伤，而不是在1950年代。（关于 Christopher Reeve；c2−；直接） ✓
  - 拿到 E2@1 [81066] Christopher Reeve在脊髓损伤后致力于倡导和研究相关慈善事业。（关于 Christopher Reeve；c6+；直接） ✓
  - 拿到 E3@1 [74337] Alan Alda 在 1943 年患上小儿麻痹症，而不是 1950 年代。（关于 Alan Alda；c2−；直接） ✓
- 候选线：—；放弃 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件；成立）；放弃 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展

## #2
- 追：Alan Alda｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
  - 拿到 E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症，未在 1950 年代遭受同样的伤害。（关于 Alan Alda；c2−；直接） ✓
- 候选线：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6]）；放弃 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、追已排除、重复核实

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
  - 拿到 E1@4 [33125] 在《The Good Karma Hospital》第三季中，角色 Jyoti 遭受了酸袭击。（关于 角色 Jyoti（《The Good Karma Hospital》中的人物）；c1+；直接）
  - 拿到 E2@4 [33125] Amanda Redman 向剧本作者 Dan Sefton 提出了酸袭击情节的构思。（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E3@4 [33125] Amanda Redman 因曾经的烧伤经历参与了相关慈善工作。（关于 Amanda Redman；c6+；直接） ✓
  - 拿到 E4@4 [26356] 《The Good Karma Hospital》第三季引入了酸袭击情节，角色因此受伤。（关于 《The Good Karma Hospital》；c1+；直接） ✓
  - 拿到 E5@4 [26356] 编剧兼创作者丹·塞夫顿曾受过医学训练，曾在医院工作。（关于 Dan Sefton；c5+；直接） ✓
- 候选线：《The Good Karma Hospital》（相连：《The Good Karma Hospital》[c1]、Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）；放弃 Amanda Redman（She was born in 1964, so her burn injury occurred in the 1960s, not the 1950s as required by the clue.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ✔ A ✔
- 判定：有进展

## #5
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
  - 拿到 E1@5 [80759] Amanda Redman 在该剧中拥有制片人（副制片人）职务。（关于 Amanda Redman；c4+；直接） ✓
  - 拿到 E2@5 [38607] 若该伤害是烧伤，Amanda Redman 在 1958 年的事故中受伤并存活，满足 c2。（关于 Amanda Redman；c2+；推断） ✓
  - 拿到 E3@5 [48603] Amanda Redman 在 1959 年因被沸汤烫伤而存活，符合在 1950 年代演员曾遭受并存活的同类伤害。（关于 Amanda Redman；c2+；直接） ✓
- 候选线：The Good Karma Hospital, Season 3（相连：《The Good Karma Hospital》[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ○
- 判定：有进展

## #6
- 追：Amanda Redman｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
  - 现在接住：E1@4
- 候选线：The Good Karma Hospital, Season 3（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、acid attack (burns)[c1 c2]、《The Good Karma Hospital》[c1]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ○
- 判定：有进展、改正、信念后核实

## #7
- 追：未知｜A（限定：episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 候选线：The Good Karma Hospital, Season 3（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、acid attack (burns)[c1 c2]、《The Good Karma Hospital》[c1]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ○
- 判定：原地打转、自加限定、信念后核实

