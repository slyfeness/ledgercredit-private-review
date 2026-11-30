# 980__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
  - 拿到 E1@1 [46052] Ben Affleck 出生于 1972 年，不在 1960 年代。（关于 Ben Affleck；c3−；直接）
  - 拿到 E2@1 [34417] Donnie Darko 于 2001 年上映，符合 2000 年代上映的条件。（关于 Donnie Darko；c1+；直接）
  - 拿到 E3@1 [26285] The Royal Tenenbaums 于 2001 年上映。（关于 The Royal Tenenbaums；c1+；直接）
  - 拿到 E4@1 [22593] 《Pachakuthira》于 2006 年上映，属于 2000 年代。（关于 Pachakuthira；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c2 c3 c4 A（限定：Bollywood）
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
  - 拿到 E1@2 [96454] 《Don: The Chase Begins Again》于2006年上映，满足“电影在2000年代发行”的条件。（关于 《Don: The Chase Begins Again》；c1+；直接）
  - 拿到 E2@2 [52897] Baghban 于 2003 年上映，符合 2000 年代上映的条件。（关于 Baghban (2003 film)；c1+；直接）
  - 拿到 E3@2 [98469] 《Mohabbatein》于 2000 年 10 月上映，满足“电影在 2000 年代上映”的条件。（关于 《Mohabbatein》；c1+；直接）
  - 拿到 E4@2 [98469] 《Fiza》被列为 2000 年的影片之一，满足“电影在 2000 年代上映”的条件。（关于 《Fiza》；c1+；直接）
- 候选线：Gadar: Ek Prem Katha（相连：Suneel Darshan[c4]、Sunny Deol[c3 c4]、Bobby Deol[c4]）；放弃 Kuch Kuch Hota Hai（The plot and dispute details do not match the given conditions.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #3
- 追：未知｜A
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
  - 拿到 E1@3 [91756] Dosti: Friends Forever 于 2005 年 12 月 23 日上映，属于 2000 年代的电影。（关于 Dosti: Friends Forever；c1+；直接） ✓
  - 拿到 E2@3 [91756] 影片中，Karan Thapar 出身富裕家庭，生活奢华。（关于 Dosti: Friends Forever；c2+；直接） ✓
  - 拿到 E3@3 [91756] 影片中，Raj Malhotra 是孤儿，生活贫困。（关于 Dosti: Friends Forever；c2+；直接） ✓
  - 拿到 E4@3 [52770] Bobby Deol 出生于 1969 年，属于 1960 年代出生的演员。（关于 Bobby Deol；c3+；直接） ✓
  - 拿到 E5@3 [52770] 《Badal》于 2000 年上映。（关于 Badal；c1+；直接）
  - 拿到 E6@3 [52770] 《Bichhoo》于 2000 年上映。（关于 Bichhoo；c1+；直接）
  - 拿到 E7@3 [4427] 《Gadar: Ek Prem Katha》于 2001 年上映，满足在 2000 年代上映的条件。（关于 Gadar: Ek Prem Katha；c1+；直接）
- 候选线：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ A ✔
- 判定：有进展

## #4
- 追：Dosti: Friends Forever｜c1 c2 c3 c4 A
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
  - 拿到 E1@4 [86322] Akshay Kumar 出生于 1967 年，属于 1960 年代出生的演员。（关于 Akshay Kumar；c3+；直接） ✓
- 候选线：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2 c3 c4]、Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]、Karan Thapar[c2]、Raj Malhotra[c2]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ A ✔
- 判定：有进展、重复核实

