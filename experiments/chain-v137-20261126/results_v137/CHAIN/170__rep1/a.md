# 170__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5（限定：polio spinal injury）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
  - 拿到 E1@1 [74337] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接） ✓
  - 拿到 E2@1 [56351] 克里斯托弗·里夫在受伤后积极参与支持残障儿童和脊髓损伤患者的宣传活动。（关于 Christopher Reeve；c6+；直接） ✓
- 候选线：—；放弃 Alan Alda（His polio infection was in 1943, not the 1950s as required.；依据 条件；成立）；放弃 Christopher Reeve（His injury occurred in 1995, not the 1950s as required.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、自加限定

## #2
- 追：Alan Alda｜c1 c4 c5
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
  - 拿到 E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接） ✓
- 候选线：The Waltons（相连：polio[c1 c2 c3 c4 c6]）；放弃 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、追已排除

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 候选线：—；放弃 The Waltons（does not match the described injury/actor scenario；依据 无依据；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
  - 拿到 E1@4 [33125] Amanda Redman 向剧作者 Dan Sefton 提出了酸袭击情节（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E2@4 [33125] 角色 Jyoti 在剧中遭受了酸袭击（关于 Jyoti（《The Good Karma Hospital》中的角色）；c1+；直接）
  - 拿到 E3@4 [26356] 《The Good Karma Hospital》第三季引入了酸袭击情节，角色将遭受此类伤害。（关于 The Good Karma Hospital；c1+；推断） ✓
  - 拿到 E4@4 [26356] 演员 Amanda Redman 向编剧 Dan Sefton 提出了燃烧情节的创意。（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E5@4 [26356] 编剧兼创作者 Dan Sefton 曾受过医学训练，是一名受过培训的医生。（关于 Dan Sefton；c5+；直接） ✓
- 候选线：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）；放弃 Amanda Redman（Her burns occurred in the early 1960s (she was born in 1964), not in the 1950s as required.；依据 条件；不成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：有进展、放过线索

## #5
- 追：Amanda Redman｜c2 c4；Good Karma Hospital｜c1
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
  - 拿到 E1@5 [80759] Amanda Redman 获得了制片人信用。（关于 Amanda Redman；c4+；直接） ✓
  - 拿到 E2@5 [38607] Amanda Redman 在 1958 年因烫伤事故受伤并存活，符合演员在 1950 年代遭受并幸存同类伤害的条件。（关于 Amanda Redman；c2+；直接） ✓
  - 拿到 E3@5 [48603] Amanda Redman 在 1950 年代因被热汤烫伤而留下烧伤疤痕，符合条件 c2。（关于 Amanda Redman；c2+；推断） ✓
- 候选线：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ○ A ✔
- 判定：有进展

## #6
- 追：The Good Karma Hospital｜c1 c2；Amanda Redman｜c4
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
  - 现在接住：E2@4
- 候选线：The Good Karma Hospital（相连：The Good Karma Hospital[]、Season 3[]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti（《The Good Karma Hospital》中的角色）[c1]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ○ A ✔
- 判定：有进展、重复核实、改正、信念后核实

## #7
- 追：The Good Karma Hospital｜c1
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 候选线：The Good Karma Hospital（相连：Jyoti（《The Good Karma Hospital》中的角色）[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[]、Season 3[]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ✔ c6 ○ A ✔
- 判定：原地打转、信念后核实

