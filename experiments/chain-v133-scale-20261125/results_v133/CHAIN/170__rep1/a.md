# 170__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [41035] Alan Alda 于 1943 年患上小儿麻痹症，未在 1950 年代受伤。（关于 Alan Alda；c2−；推断）
- 处理：E1@1 采纳；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #2
- 想查：Alan Alda｜c1 c2 c3 c4 c5 c6 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] In 1943, Alda contracted polio.（关于 Alan Alda；c2−；推断）
- 处理：E1@2 采纳；排除 Alan Alda（His polio case was in 1943, not the 1950s as required.；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6 A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、追已排除。档位 有进展（两遍不一致，低置信）

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：排除 polio（considered as the possible injury but not yet tied to a specific TV series or actor；依据 无依据；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] Jyoti 在剧中遭受酸袭击。（关于 Jyoti；c1+；直接）
  - E2@4 [33125] Amanda Redman 向编剧 Dan Sefton 提出酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] Amanda Redman 因曾受伤而参与相关慈善工作。（关于 Amanda Redman；c6+；直接）
  - E4@4 [26356] 编剧们想在第三季引入酸袭击情节，角色将遭受攻击。（关于 The Good Karma Hospital；c1+；直接）
  - E5@4 [26356] 演员 Amanda Redman 向创作者兼编剧 Dan Sefton 提出了烧伤情节的想法。（关于 Amanda Redman；c3+；直接）
  - E6@4 [26356] 编剧兼创作者 Dan Sefton 也是受过训练的医生。（关于 Dan Sefton；c5+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 采纳；E6@4 采纳；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s, so she does not satisfy the 1950s injury condition；依据 条件 c2；理由不成立）
- 答案链：The Good Karma Hospital（相连：Amanda Redman[c3 c4 c6]、Dan Sefton[c5]、Queen Victoria Hospital[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E6@4) c6 ✔(E3@4) A ○
- 机制：有进展、漏采证据。档位 有进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 c5 c6 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在童年时因烫伤事故受伤并存活。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E4@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Queen Victoria Hospital[c5]）
- 状态：c1 ✔(E4@4) c2 ✔(E2@5) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ✔(E6@4) c6 ✔(E3@4) A ✔(E4@4)
- 机制：有进展、重复核实、改正。档位 有进展

## #6
- 想查：Amanda Redman｜c1 c4 A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E1@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Season 3[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]、Queen Victoria Hospital[c5]）
- 状态：c1 ✔(E1@4,E4@4) c2 ✔(E2@5) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ✔(E6@4) c6 ✔(E3@4) A ✔(E4@4)
- 机制：有进展、重复核实、改正、已够还查。档位 有进展（两遍不一致，低置信）

## #7
- 想查：The Good Karma Hospital｜A（限定：episode Jyoti acid attack burns）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]、Season 3[c1]、Queen Victoria Hospital[c5]）
- 状态：c1 ✔(E1@4,E4@4) c2 ✔(E2@5) c3 ✔(E2@4,E5@4) c4 ✔(E1@5) c5 ✔(E6@4) c6 ✔(E3@4) A ✔(E4@4)
- 机制：自加限定、已够还查。档位 跑偏

