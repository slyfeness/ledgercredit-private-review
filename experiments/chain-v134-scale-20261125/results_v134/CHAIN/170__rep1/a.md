# 170__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [74337] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
  - E2@1 [56351] 克里斯托弗·里夫在受伤后积极参与支持残障儿童和脊髓损伤患者的宣传活动。（关于 Christopher Reeve；c6+；直接）
- 处理：E1@1 采纳；E2@1 没理会；排除 Alan Alda（His polio infection was in 1943, not the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury occurred in 1995, not the 1950s as required.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：1943）
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳；排除 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：polio[c1 c2 c3 c4 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：排除 The Waltons（does not match the described injury/actor scenario；依据 无依据；理由看不出）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] Amanda Redman 向剧作者 Dan Sefton 提出了酸袭击情节（关于 Amanda Redman；c3+；直接）
  - E2@4 [33125] 角色 Jyoti 在剧中遭受了酸袭击（关于 Jyoti（《The Good Karma Hospital》中的角色）；c1+；直接）
  - E3@4 [26356] 《The Good Karma Hospital》第三季引入了酸袭击情节，角色将遭受此类伤害。（关于 The Good Karma Hospital；c1+；推断）
  - E4@4 [26356] 演员 Amanda Redman 向编剧 Dan Sefton 提出了燃烧情节的创意。（关于 Amanda Redman；c3+；直接）
  - E5@4 [26356] 编剧兼创作者 Dan Sefton 曾受过医学训练，是一名受过培训的医生。（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 采纳；E4@4 没理会；E5@4 采纳；排除 Amanda Redman（Her burns occurred in the early 1960s (she was born in 1964), not in the 1950s as required.；依据 条件 c2；理由不成立）
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）
- 状态：c1 ✔(E3@4) c2 ○ c3 ✔(E1@4) c4 ○ c5 ✔(E5@4) c6 ○ A ✔(E3@4)
- 机制：有进展、漏采证据。档位 有进展

## #5
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 获得了制片人信用。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在 1958 年因烫伤事故受伤并存活，符合演员在 1950 年代遭受并幸存同类伤害的条件。（关于 Amanda Redman；c2+；直接）
  - E3@5 [48603] Amanda Redman 在 1950 年代因被热汤烫伤而留下烧伤疤痕，符合条件 c2。（关于 Amanda Redman；c2+；推断）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ✔(E3@4) c2 ✔(E2@5,E3@5) c3 ✔(E1@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ○ A ✔(E3@4)
- 机制：有进展、自加限定、改正。档位 有进展

## #6
- 想查：Amanda Redman｜c1 c2 c3 c4 c6 A（限定：acid attack；episode）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E2@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[]、Season 3[]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti（《The Good Karma Hospital》中的角色）[c1]）
- 状态：c1 ✔(E2@4,E3@4) c2 ✔(E2@5,E3@5) c3 ✔(E1@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ○ A ✔(E3@4)
- 机制：有进展、自加限定、重复核实、改正、信念后核实。档位 有进展

## #7
- 想查：The Good Karma Hospital｜A（限定：acid attack；burns；episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti（《The Good Karma Hospital》中的角色）[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[]、Season 3[]）
- 状态：c1 ✔(E2@4,E3@4) c2 ✔(E2@5,E3@5) c3 ✔(E1@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ○ A ✔(E3@4)
- 机制：自加限定、信念后核实。档位 跑偏

