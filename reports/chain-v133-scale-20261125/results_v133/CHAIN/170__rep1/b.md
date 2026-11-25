# 170__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：polio spinal injury）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：Alan Alda｜c1 c2 c3 c4 c5 c6
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 不信；排除 Alan Alda（His polio occurred in 1943, not the 1950s as required；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：追已排除。档位 无进展

## #3
- 想查：未知｜A（限定：polio）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：排除 The Waltons（Does not match the 1950s actor injury, writer's hospital background, or charity advocacy criteria；依据 条件 c2 c5 c6；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #4
- 想查：未知｜A（限定：polio；episode）
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] 在第三季中，角色 Jyoti 遭受酸袭击并需应对烧伤。（关于 The Good Karma Hospital；c1+；直接）
  - E2@4 [33125] Amanda Redman 向编剧 Dan Sefton 提议了酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] Amanda Redman 参与了针对烧伤受害者的慈善工作。（关于 Amanda Redman；c6+；直接）
  - E4@4 [26356] Actress Amanda Redman who plays Doctor Lydia Fonsceca in the series, proposed the idea of a burns storyline to The Good Karma creator and writer Dan Sefton.（关于 Amanda Redman；c3+；直接）
  - E5@4 [26356] Dan Sefton, who is also a trained doctor.（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s, so she does not satisfy the 1950s injury condition；依据 条件 c2；理由不成立）
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ✔(E1@4) c2 ○ c3 ✔(E2@4,E4@4) c4 ○ c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E1@4)
- 机制：有进展、自加限定。档位 有进展

## #5
- 想查：Amanda Redman｜c1 c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda在18个月大时被汤烫伤，导致全身75%的烧伤。（关于 Amanda Redman；c2+；推断）
  - E3@5 [48603] Redman 在 18 个月大时被沸汤烫伤，导致左臂严重烧伤并留下疤痕。（关于 Amanda Redman；c2+；直接）
  - E4@5 [54838] Amanda Redman 出演《The Good Karma Hospital》。（关于 Amanda Redman；A+；直接）
  - E5@5 [54838] 《The Good Karma Hospital》第三季已于2020年3月15日播出。（关于 The Good Karma Hospital；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 没理会；E4@5 采纳；E5@5 采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E5@5)
- 机制：有进展、重复核实、放过线索、漏采证据。档位 有进展

## #6
- 想查：The Good Karma Hospital｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E3@5 现在采纳
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5,E3@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E5@5)
- 机制：重复核实、改正、已够还查。档位 冗余

## #7
- 想查：Jyoti｜c1 A（限定：Jyoti episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@5,E3@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ✔(E5@4) c6 ✔(E3@4) A ✔(E5@5)
- 机制：自加限定、已够还查。档位 跑偏

