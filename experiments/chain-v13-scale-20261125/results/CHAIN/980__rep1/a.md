# 980__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
- 返回：新 5 旧 0
  - E1@1 [54054] 《Ocean's Eleven》在2000年代上映，满足c1条件。（关于 Ocean's Eleven；c1+；推断）
  - E2@1 [54054] 《Donnie Darko》在2000年代上映，满足c1条件。（关于 Donnie Darko；c1+；推断）
  - E3@1 [54054] 《Brokeback Mountain》在2000年代上映，满足c1条件。（关于 Brokeback Mountain；c1+；推断）
  - E4@1 [46052] Ben Affleck 出生于 1972 年，不在 1960 年代（关于 Ben Affleck；c3−；直接）
  - E5@1 [46052] Casey Affleck 出生于 1975 年，不在 1960 年代（关于 Casey Affleck；c3−；直接）
  - E6@1 [46052] 《Good Will Hunting》于 1997 年上映，不在 2000 年代（关于 Good Will Hunting；c1−；直接）
  - E7@1 [34417] 《Donnie Darko》于 2001 年上映，满足在 2000 年代上映的条件。（关于 《Donnie Darko》；c1+；直接）
  - E8@1 [26285] 《The Royal Tenenbaums》于2001年上映，满足在2000年代上映的条件。（关于 The Royal Tenenbaums；c1+；直接）
  - E9@1 [26285] 《I Am Sam》于2001年上映，满足在2000年代上映的条件。（关于 I Am Sam；c1+；直接）
  - E10@1 [26285] 《Grosse Point Blank》于1997年上映，不满足在2000年代上映的条件。（关于 Grosse Point Blank；c1−；直接）
  - E11@1 [22593] 《Pachakuthira》于2006年上映，满足该电影在2000年代发布的条件。（关于 Pachakuthira；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会；E8@1 没理会；E9@1 没理会；E10@1 没理会；E11@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：截至2023年11月，导演与其中一位演员的兄弟存在争议。；搜索2000年代的宝莱坞电影，这些电影的演员出生于1960年代，并且涉及导演与演员兄弟之间的争议。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A（限定：Bollywood）
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
- 返回：新 5 旧 0
  - E1@2 [96454] 《Don: The Chase Begins Again》于2006年上映，满足电影在2000年代发行的条件。（关于 Don: The Chase Begins Again；c1+；直接）
  - E2@2 [96454] 《Mujhse Dosti Karoge》于2002年上映，满足电影在2000年代发行的条件。（关于 Mujhse Dosti Karoge；c1+；直接）
  - E3@2 [52897] Baghban 的标题中标注为 2003 年电影，表明其在 2000 年代上映。（关于 Baghban (2003 film)；c1+；直接）
  - E4@2 [52897] Baghban 于 2003 年 10 月在印度上映，满足 2000 年代上映的条件。（关于 Baghban (2003 film)；c1+；直接）
  - E5@2 [98469] 《Mohabbatein》于 2000 年 10 月上映。（关于 Mohabbatein；c1+；直接）
  - E6@2 [98469] 《Fiza》是 2000 年的电影。（关于 Fiza；c1+；推断）
  - E7@2 [98469] 《Mission Kashmir》是 2000 年的电影。（关于 Mission Kashmir；c1+；推断）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 没理会；排除 Kuch Kuch Hota Hai（The director‑actor brother dispute detail does not match；依据 条件 c4；理由成立）
- 答案链：Gadar: Ek Prem Katha（相连：Gadar: Ek Prem Katha[c1 c2 c3 c4]、Sunny Deol[c3 c4]、Suneel Darshan[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #3
- 想查：Suneel Darshan｜c4 A；Sunny Deol｜c4 A
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
- 返回：新 4 旧 1
  - E1@3 [91756] 电影的名称是《Dosti: Friends Forever》。（关于 Dosti: Friends Forever；A+；直接）
  - E2@3 [91756] 《Dosti: Friends Forever》是由 Suneel Darshan 导演的电影。（关于 Suneel Darshan；A+；直接）
  - E3@3 [4427] 该电影于 2001 年 6 月 15 日上映，属于 2000 年代。（关于 Gadar: Ek Prem Katha；c1+；直接）
  - E4@3 [4427] 文档标题和多处列出电影名称 Gadar: Ek Prem Katha。（关于 Gadar: Ek Prem Katha；A+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 没理会；E4@3 没理会
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #4
- 想查：Dosti: Friends Forever｜c1 c3 c4 A
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
- 返回：新 2 旧 3
  - E1@4 [86322] Akshay Kumar 出生于 1967 年，属于 1960 年代出生的演员。（关于 Akshay Kumar；c3+；直接）
- 处理：E1@4 采纳
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Karan Thapar[c2]、Raj Malhotra[c2]、Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ A ✔(E1@3)
- 机制：有进展、重复核实。档位 有进展（两遍不一致，低置信）

