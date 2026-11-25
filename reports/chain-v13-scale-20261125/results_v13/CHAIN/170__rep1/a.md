# 170__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：polio, spinal injury）
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
  - E1@1 [98249] Don "Creesh" Hornsby 在 1950 年因小儿麻痹症（Polio）去世，未存活。（关于 Don "Creesh" Hornsby；c2−；直接）
  - E2@1 [81066] 克里斯托弗·里夫在脊髓受伤后致力于倡导相关事业。（关于 Christopher Reeve；c6+；直接）
  - E3@1 [81066] 文中未提及克里斯托弗·里夫参与针对该伤害的宣传活动。（关于 Christopher Reeve；c6−；推断）
  - E4@1 [81066] 克里斯托弗·里夫于1995年因马摔伤导致脊髓损伤，而非1950年代。（关于 Christopher Reeve；c2−；直接）
  - E5@1 [41035] Alan Alda 在 1943 年感染了脊髓灰质炎（polio）。（关于 Alan Alda；c2+；直接）
  - E6@1 [41035] Alan Alda 在 1943 年感染了脊髓灰质炎，而不是在 1950 年代。（关于 Alan Alda；c2−；直接）
  - E7@1 [56351] 克里斯托弗·里夫于1996年创立了克里斯托弗与戴娜·里夫基金会，以推动脊髓损伤研究。（关于 Christopher Reeve；c6+；直接）
  - E8@1 [56351] 他积极参与支持残障儿童和截瘫患者的宣传活动，并在参议院小组委员会作证，倡导干细胞研究。（关于 Christopher Reeve；c6+；直接）
  - E9@1 [56351] 他创立了克里斯托弗·里夫瘫痪基金会。（关于 Christopher Reeve；c6+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 采纳；E5@1 采纳；E6@1 采纳；E7@1 没理会；E8@1 没理会；E9@1 没理会；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required.；依据 条件 c2；理由成立）；排除 Christopher Reeve（His injury happened in 1995, not in the 1950s as required.；依据 条件 c2；理由成立）
- 答案链：—（相连：Alan Alda[c2 c3 c4 c6]）
- 状态：c1 ○ c2 ✘(E6@1) c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #2
- 想查：Alan Alda｜c1 c2 c4 c5 A
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [36587] Alan Alda 被称为制片人，表明他拥有制片人信用。（关于 Alan Alda；c4+；推断）
  - E2@2 [36587] Alan Alda 在《M*A*S*H》中出演了 11 个季。（关于 Alan Alda；A+；直接）
  - E3@2 [36587] Alan Alda 在《The West Wing》第六季中出演。（关于 Alan Alda；A+；直接）
- 处理：E1@2 采纳；E2@2 没理会；E3@2 没理会；排除 Alan Alda（His polio infection occurred in 1943, not in the 1950s as required；依据 条件 c2；理由成立）
- 答案链：The Waltons
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、追已排除、重复核实、放过线索。档位 有进展（两遍不一致，低置信）

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：polio）
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：E1@1 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展（两遍不一致，低置信）

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：polio）
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [33125] Amanda Redman 在童年时曾因严重烧伤而存活下来（文中未说明是否在 1950 年代）（关于 Amanda Redman；c2+；推断）
  - E2@4 [33125] Amanda Redman 向剧本作者 Dan Sefton 提出了酸袭击情节的构思（关于 Amanda Redman；c3+；直接）
  - E3@4 [33125] Amanda Redman 因自身烧伤经历而参与了相关慈善工作（关于 Amanda Redman；c6+；直接）
  - E4@4 [26356] Amanda Redman 向剧作家 Dan Sefton 提出了燃烧情节的想法。（关于 Amanda Redman；c3+；直接）
  - E5@4 [26356] Amanda Redman 在 18 个月大时被烫伤，符合她在现实中曾遭受相同的烧伤（但文中未提及 1950 年代）。（关于 Amanda Redman；c2+；推断）
  - E6@4 [26356] The Good Karma Hospital 第三季包含酸袭击情节。（关于 The Good Karma Hospital；A+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳；E6@4 没理会；排除 Amanda Redman（Her burns occurred in the early 1960s, not the 1950s, so she does not meet the 1950s injury condition.；依据 条件 c2；理由不成立）
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@4,E5@4) c3 ✔(E2@4,E4@4) c4 ○ c5 ○ c6 ✔(E3@4) A ○
- 机制：有进展、自加限定、放过线索、漏采证据。档位 有进展

## #5
- 想查：Amanda Redman｜c1 c2 c3 c4 c5 c6 A（限定：burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [80759] Amanda Redman 是副制片人（关于 Amanda Redman；c4+；直接）
  - E2@5 [80759] 《The Good Karma Hospital》第3季第4集（关于 《The Good Karma Hospital》；A+；直接）
  - E3@5 [38607] Amanda Redman在1958年（Boxing Day）被烫伤，烧伤约占全身75%，随后存活下来。（关于 Amanda Redman；c2+；推断）
  - E4@5 [38607] Amanda Redman在《The Good Karma Hospital》第四季中饰演 Dr. Lydia Fonseca。（关于 Amanda Redman；A+；推断）
  - E5@5 [48603] Amanda Redman 在 1950 年代因被热汤烫伤而受伤并存活。（关于 Amanda Redman；c2+；推断）
  - E6@5 [54838] 文档中提到《Good Karma Hospital》已回归第三季。（关于 Good Karma Hospital；A+；直接）
  - E7@5 [54838] 文档中指出《Good Karma Hospital》第三季于2020年3月15日回归。（关于 Good Karma Hospital；A+；直接）
  - E8@5 [54838] 文档中出现“Series three”。（关于 Good Karma Hospital；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 没理会；E5@5 采纳；E6@5 采纳；E7@5 没理会；E8@5 采纳；E6@4 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@4,E3@5,E5@4,E5@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ✔(E2@5,E6@4,E6@5,E8@5)
- 机制：有进展、自加限定、追已排除、重复核实、放过线索、漏采证据、改正。档位 有进展

## #6
- 想查：Amanda Redman｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：E4@5 现在采纳；E7@5 现在采纳
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@4,E3@5,E5@4,E5@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ✔(E2@5,E6@4,E6@5,E7@5,E8@5)
- 机制：有进展、追已排除、改正、信念后核实。档位 有进展（两遍不一致，低置信）

## #7
- 想查：The Good Karma Hospital Season 3｜A（限定：episode；acid attack；burns）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：Jyoti[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[c1]）
- 状态：c1 ○ c2 ✔(E1@4,E3@5,E5@4,E5@5) c3 ✔(E2@4,E4@4) c4 ✔(E1@5) c5 ○ c6 ✔(E3@4) A ✔(E2@5,E6@4,E6@5,E7@5,E8@5)
- 机制：自加限定、重复核实、信念后核实。档位 冗余（两遍不一致，低置信）

