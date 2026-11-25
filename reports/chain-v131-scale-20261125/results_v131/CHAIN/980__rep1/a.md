# 980__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
- 返回：新 5 旧 0
  - E1@1 [46052] Ben Affleck 出生于 1972 年，不在 1960 年代。（关于 Ben Affleck；c3−；直接）
  - E2@1 [46052] Casey Affleck 出生于 1975 年，不在 1960 年代。（关于 Casey Affleck；c3−；直接）
  - E3@1 [46052] 《Good Will Hunting》于 1997 年上映，不在 2000 年代。（关于 Good Will Hunting；c1−；直接）
  - E4@1 [34417] 《Donnie Darko》于 2001 年上映，符合 2000 年代上映的条件。（关于 《Donnie Darko》；c1+；直接）
  - E5@1 [26285] 《The Royal Tenenbaums》于 2001 年上映，符合“2000 年代上映”的条件。（关于 The Royal Tenenbaums；c1+；直接）
  - E6@1 [26285] 《I Am Sam》于 2001 年上映，符合“2000 年代上映”的条件。（关于 I Am Sam；c1+；直接）
  - E7@1 [22593] 《Pachakuthira》于 2006 年上映，满足电影在 2000 年代发行的条件。（关于 Pachakuthira；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会；排除 Bollywood（The description seemed possibly about a Bollywood movie, but no specific match was found；依据 无依据；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：2000年代的宝莱坞电影。；演员出生于1960年代。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A（限定：Bollywood）
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
- 返回：新 5 旧 0
  - E1@2 [96454] 《Don: The Chase Begins Again》于2006年上映，满足2000年代发行的条件。（关于 《Don: The Chase Begins Again》；c1+；直接）
  - E2@2 [96454] 《Don: The Chase Begins Again》的情节涉及黑帮大佬与普通人两位背景截然不同的角色。（关于 《Don: The Chase Begins Again》；c2+；直接）
  - E3@2 [52897] 《Baghban (2003 film)》于 2003 年上映，符合 2000 年代上映的条件。（关于 Baghban (2003 film)；c1+；直接）
  - E4@2 [98469] 该句指出 2000 年上映了《Mohabbatein》。（关于 《From 'Mohabbatein' to 'Fiza': Bollywood films that completed two decades in 2020》的作者；c1+；直接）
  - E5@2 [98469] 该句指出 2000 年上映了《Fiza》。（关于 《From 'Mohabbatein' to 'Fiza': Bollywood films that completed two decades in 2020》的作者；c1+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；排除 Kuch Kuch Hota Hai（the director‑actor brother dispute detail does not match this film；依据 条件 c4；理由成立）
- 答案链：Gadar: Ek Prem Katha（相连：Gadar: Ek Prem Katha[c1 c2]、Sunny Deol[c3]、Suneel Darshan[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展（两遍不一致，低置信）

## #3
- 想查：未知｜c4 A
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
- 返回：新 4 旧 1
  - E1@3 [91756] 电影名为 Dosti: Friends Forever（关于 Dosti: Friends Forever；A+；直接）
  - E2@3 [4427] 文档标题为 “Gadar: Ek Prem Katha - Wikipedia”，说明电影名为 Gadar: Ek Prem Katha。（关于 Gadar: Ek Prem Katha；A+；直接）
- 处理：E1@3 采纳；E2@3 没理会
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ✔(E1@3)
- 机制：有进展、放过线索。档位 有进展

## #4
- 想查：Dosti: Friends Forever｜c1 c2 A；Akshay Kumar｜c3；Sunny Deol｜c4
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
- 返回：新 2 旧 3
  - E1@4 [86322] 阿克谢·库马尔出生于1967年，满足演员出生于1960年代的条件。（关于 Akshay Kumar；c3+；直接）
- 处理：E1@4 采纳
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1]、Karan Thapar[c2]、Raj Malhotra[c2]、Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ A ✔(E1@3)
- 机制：有进展、重复核实。档位 有进展

