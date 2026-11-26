# 170__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5（限定：polio spinal injury）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
  - 拿到 E1@1 [56351] 克里斯托弗·里夫在 1995 年因马术事故导致颈部以下瘫痪后，积极参与支持残障儿童和脊髓损伤患者的宣传活动。（关于 克里斯托弗·里夫；c6+；直接）
- 候选线：—；放弃 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件；成立）；放弃 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：自加限定

## #2
- 追：Alan Alda｜c1 c4 c5
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
  - 拿到 E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接） ✓
- 候选线：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6]）；放弃 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、追已排除

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
  - 拿到 E1@4 [33125] 在《The Good Karma Hospital》第三季中，角色 Jyoti 遭受酸性攻击。（关于 角色 Jyoti；c1+；直接）
  - 拿到 E2@4 [33125] Amanda Redman 向剧本作者 Dan Sefton 提出了酸性攻击情节。（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E3@4 [33125] Amanda Redman 因曾经的烧伤经历而参与相关慈善工作。（关于 Amanda Redman；c6+；直接） ✓
  - 拿到 E4@4 [26356] 《The Good Karma Hospital》第三季将出现酸袭击情节，角色会受到伤害。（关于 《The Good Karma Hospital》；c1+；直接） ✓
  - 拿到 E5@4 [26356] Amanda Redman 向编剧 Dan Sefton 提议烧伤情节。（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E6@4 [26356] 编剧兼创作者 Dan Sefton 曾接受医学训练，曾在医院工作。（关于 Dan Sefton；c5+；直接） ✓
- 候选线：《The Good Karma Hospital》（相连：《The Good Karma Hospital》[c1]、Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）；放弃 Amanda Redman（She was born in 1964, so her burn injury occurred in the 1960s, not the 1950s as required by the clue.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ✔ A ✔
- 判定：有进展、放过线索

## #5
- 追：Amanda Redman｜c2 c4（限定：burns）；Good Karma Hospital｜c1（限定：burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
  - 拿到 E1@5 [80759] Amanda Redman 获得了制片人职务（副制片人）。（关于 Amanda Redman；c4+；直接） ✓
  - 拿到 E2@5 [38607] Amanda Redman在1958年因烫伤受伤并存活。（关于 Amanda Redman；c2+；直接） ✓
- 候选线：The Good Karma Hospital, Season 3（相连：《The Good Karma Hospital》[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ○
- 判定：有进展、自加限定、重复核实

## #6
- 追：The Good Karma Hospital｜c1 c4（限定：acid attack burns）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
  - 现在接住：E1@4
- 候选线：The Good Karma Hospital, Season 3（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、acid attack (burns)[c1 c2]、《The Good Karma Hospital》[c1]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ○
- 判定：有进展、自加限定、重复核实、改正、信念后核实

## #7
- 追：The Good Karma Hospital｜（没问）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 候选线：The Good Karma Hospital, Season 3（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、acid attack (burns)[c1 c2]、《The Good Karma Hospital》[c1]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ○
- 判定：查没问的、信念后核实

