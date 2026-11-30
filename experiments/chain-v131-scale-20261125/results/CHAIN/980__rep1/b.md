# 980__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
- 返回：新 5 旧 0
  - E1@1 [46052] Ben Affleck 出生于 1972 年，不在 1960 年代。（关于 Ben Affleck；c3−；直接）
  - E2@1 [46052] Casey Affleck 出生于 1975 年，不在 1960 年代。（关于 Casey Affleck；c3−；直接）
  - E3@1 [34417] Donnie Darko 于 2001 年上映，满足 2000 年代上映的条件。（关于 Donnie Darko；c1+；直接）
  - E4@1 [34417] High Fidelity 于 2000 年上映，满足 2000 年代上映的条件。（关于 High Fidelity；c1+；直接）
  - E5@1 [26285] 《The Royal Tenenbaums》于 2001 年上映，符合 2000 年代上映的条件。（关于 The Royal Tenenbaums；c1+；直接）
  - E6@1 [22593] 《Pachakuthira》于2006年上映，符合2000年代发行的条件。（关于 《Pachakuthira》；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—（相连：Bollywood movie[c1 c2 c3 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：截至2023年11月，导演与演员的兄弟之间存在争议。；搜索关于2000年代的宝莱坞电影，演员出生于1960年代，并且涉及导演与演员兄弟之间争议的更具体信息。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
- 返回：新 5 旧 0
  - E1@2 [96454] 《Don: The Chase Begins Again》于2006年上映，满足“电影在2000年代发行”的条件。（关于 《Don: The Chase Begins Again》；c1+；直接）
  - E2@2 [96454] 《Mujhse Dosti Karoge》于2002年上映，满足“电影在2000年代发行”的条件。（关于 《Mujhse Dosti Karoge》；c1+；直接）
  - E3@2 [52897] 《Baghban (2003 film)》于 2003 年上映，符合 2000 年代发行的条件。（关于 Baghban (2003 film)；c1+；直接）
  - E4@2 [98469] 该文指出 2000 年出现了电影《Mohabbatein》，因此《Mohabbatein》满足“在 2000 年代上映”的条件。（关于 《From 'Mohabbatein' to 'Fiza': Bollywood films that completed two decades in 2020》的作者；c1+；直接）
  - E5@2 [98469] 该文把《Fiza》列为 2000 年的佳作，暗示《Fiza》在 2000 年代上映，满足“在 2000 年代上映”的条件。（关于 《From 'Mohabbatein' to 'Fiza': Bollywood films that completed two decades in 2020》的作者；c1+；推断）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；排除 Kuch Kuch Hota Hai（Does not fit the director‑brother dispute and actor birth‑year criteria；依据 条件 c3 c4；理由成立）；排除 Gadar: Ek Prem Katha（Actors’ birth years and dispute detail do not match；依据 条件 c3 c4；理由成立）
- 答案链：—（相连：Suneel Darshan[c4]、Sunny Deol[c3]、Bobby Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 A
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
- 返回：新 4 旧 1
  - E1@3 [91756] 《Dosti: Friends Forever》于2005年12月23日上映。（关于 Dosti: Friends Forever；c1+；直接）
  - E2@3 [91756] Karan Thapar 出生于富裕家庭，生活奢华。（关于 Karan Thapar；c2+；直接）
  - E3@3 [91756] Raj Malhotra 是孤儿，生活贫困。（关于 Raj Malhotra；c2+；直接）
  - E4@3 [52770] Badal 于 2000 年上映，满足电影在 2000 年代发行的条件。（关于 Badal；c1+；直接）
  - E5@3 [52770] Bichhoo 于 2000 年上映，满足电影在 2000 年代发行的条件。（关于 Bichhoo；c1+；直接）
  - E6@3 [52770] Bobby Deol 出生于 1969 年，满足两位演员均出生于 1960 年代的条件。（关于 Bobby Deol；c3+；直接）
  - E7@3 [4427] 该电影于 2001 年 6 月 15 日上映，属于 2000 年代的作品。（关于 Gadar: Ek Prem Katha；c1+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 没理会；E5@3 没理会；E6@3 采纳；E7@3 没理会
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 状态：c1 ✔(E1@3) c2 ○ c3 ✔(E6@3) c4 ○ A ✔(E1@3)
- 机制：有进展、放过线索。档位 有进展

## #4
- 想查：未知｜c1 c2 c3 c4 A
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
- 返回：新 2 旧 3
  - E1@4 [86322] Akshay Kumar 出生于 1967 年，属于 1960 年代出生的演员。（关于 Akshay Kumar；c3+；直接）
- 处理：E1@4 采纳
- 答案链：Dosti: Friends Forever（相连：Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]、Karan Thapar[c2]、Raj Malhotra[c2]、Dosti: Friends Forever[c1 c2]）
- 状态：c1 ✔(E1@3) c2 ✔(E2@3,E3@3) c3 ✔(E1@4,E6@3) c4 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展

