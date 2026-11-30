# 170__rep1 · a

## #1
- 想查：未知｜A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [81066] 在一次导致脊髓损伤的马摔事故后，克里斯托弗·里夫致力于为同类受害者的慈善事业和相关宣传。（关于 克里斯托弗·里夫；c6+；直接）
  - E2@1 [74337] In 1943, Alda contracted polio。（关于 Alan Alda；c2−；推断）
  - E3@1 [41035] Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；推断）
  - E4@1 [56351] Reeve 的脊髓受伤促使他积极参与支持残障儿童和脊髓损伤患者的慈善活动并参加相关宣传活动。（关于 Christopher Reeve；c6+；直接）
  - E5@1 [56351] Reeve 于 1995 年因马术事故受伤，而非 1950 年代。（关于 Christopher Reeve；c2−；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳；E4@1 采纳；E5@1 采纳；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, which does not match the 1950s timeframe.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Alan Alda｜c1 c2 c3 c4 c5 c6 A（限定：1943）
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alda在1943年感染小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 不信；排除 Alan Alda（His polio case occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）
- 答案链：The Waltons（相连：The Waltons[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：自加限定、追已排除、重复核实、放过线索。档位 跑偏

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：排除 The Waltons（Does not match the injury/actor/producer criteria described；依据 条件 c1 c2 c3 c4；理由成立）
- 答案链：—（相连：polio[c2 c6]、hospital[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] 角色 Jyoti 在剧中遭受酸袭击受伤。（关于 角色 Jyoti；c1+；直接）
  - E2@4 [33125] Amanda Redman 向编剧 Dan Sefton 提出了酸袭击情节。（关于 Amanda Redman；c3+；直接）
  - E3@4 [26356] 阿曼达·雷德曼向剧作者丹·塞夫顿提出了烧伤情节的想法。（关于 Amanda Redman；c3+；直接）
  - E4@4 [26356] 丹·塞夫顿是一名受过训练的医生。（关于 Dan Sefton；c5+；推断）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳；E4@4 采纳；排除 Amanda Redman（Her burns occurred in the 1960s, not the 1950s as required；依据 条件 c2；理由不成立）
- 答案链：hospital（相连：hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E3@4) c4 ○ c5 ✔(E4@4) c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #5
- 想查：Amanda Redman｜c2 c3 c4 A
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 获得了制片人信用（副制片人）。（关于 Amanda Redman；c4+；直接）
  - E2@5 [38607] Amanda Redman 在 1958 年的童年事故中被烫伤，导致全身 75% 烧伤并存活。（关于 Amanda Redman；c2+；推断）
  - E3@5 [38607] Amanda Redman 在 ITV 剧集《The Good Karma Hospital》第四季中饰演 Dr. Lydia Fonseca。（关于 Amanda Redman；A+；推断）
  - E4@5 [48603] Redman在18个月大时（约1959年）被热汤烫伤，导致左臂严重烧伤并存活。（关于 Amanda Redman；c2+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 没理会；E4@5 采纳
- 答案链：hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、hospital[c1]）
- 状态：c1 ○ c2 ✔(E2@5,E4@5) c3 ✔(E2@4,E3@4) c4 ✔(E1@5) c5 ✔(E4@4) c6 ○ A ○
- 机制：有进展、追已排除、重复核实、放过线索、漏采证据。档位 有进展

## #6
- 想查：Amanda Redman｜A c4
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E1@4 现在采纳
- 答案链：hospital（相连：hospital[c1 c5]、Season 3[c1 A]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti (character)[c1]）
- 状态：c1 ○ c2 ✔(E2@5,E4@5) c3 ✔(E2@4,E3@4) c4 ✔(E1@5) c5 ✔(E4@4) c6 ○ A ○
- 机制：有进展、追已排除、重复核实、改正、信念后核实。档位 有进展

## #7
- 想查：Jyoti｜c1 c2 c3 c4 c5 c6 A
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：E3@5 现在采纳
- 答案链：hospital（相连：Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti (character)[c1]、hospital[c1 c5]、Season 3[c1 A]）
- 状态：c1 ○ c2 ✔(E2@5,E4@5) c3 ✔(E2@4,E3@4) c4 ✔(E1@5) c5 ✔(E4@4) c6 ○ A ○
- 机制：有进展、改正、信念后核实。档位 有进展

