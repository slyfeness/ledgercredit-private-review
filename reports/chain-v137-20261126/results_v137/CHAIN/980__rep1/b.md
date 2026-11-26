# 980__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
  - 拿到 E1@1 [34417] 2001 年的《Donnie Darko》在 2000 年代上映。（关于 Donnie Darko；c1+；直接）
  - 拿到 E2@1 [26285] 《The Royal Tenenbaums》于 2001 年上映，满足电影在 2000 年代发布的条件。（关于 《The Royal Tenenbaums》；c1+；直接）
  - 拿到 E3@1 [22593] 《Related this is a placeholder》中的电影《Pachakuthira》于 2006 年上映，满足在 2000 年代上映的条件。（关于 Pachakuthira；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c2 c3 c4（限定：Bollywood）
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
  - 拿到 E1@2 [96454] 《Don: The Chase Begins Again》于 2006 年上映，符合“2000 年代上映”的条件。（关于 《Don: The Chase Begins Again》；c1+；直接）
  - 拿到 E2@2 [96454] 《Mujhse Dosti Karoge》于 2002 年上映，符合“2000 年代上映”的条件。（关于 《Mujhse Dosti Karoge》；c1+；直接）
  - 拿到 E3@2 [52897] Baghban 于 2003 年上映，满足在 2000 年代上映的条件。（关于 Baghban (2003 film)；c1+；直接）
  - 拿到 E4@2 [98469] 《Mohabbatein》于2000年10月上映，满足电影在2000年代发布的条件。（关于 《Mohabbatein》；c1+；直接）
  - 拿到 E5@2 [98469] 句子暗示《Fiza》是2000年的电影，满足电影在2000年代发布的条件。（关于 《Fiza》；c1+；推断）
- 候选线：Gadar: Ek Prem Katha（相连：Suneel Darshan[c4]、Sunny Deol[c3 c4]、Bobby Deol[c4]）；放弃 Kuch Kuch Hota Hai（The plot and dispute details do not match the given conditions.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #3
- 追：Suneel Darshan｜c4；Sunny Deol｜c4
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
  - 拿到 E1@3 [91756] 《Dosti: Friends Forever》于 2005 年上映，属于 2000 年代。（关于 《Dosti: Friends Forever》；c1+；直接） ✓
  - 拿到 E2@3 [91756] 剧情中，富裕的 Karan 与贫穷的 Raj 成为朋友，体现了背景悬殊。（关于 《Dosti: Friends Forever》；c2+；直接） ✓
  - 拿到 E3@3 [52770] Bobby Deol 出生于 1969 年，属于 1960 年代出生。（关于 Bobby Deol；c3+；直接） ✓
  - 拿到 E4@3 [4427] 《Gadar: Ek Prem Katha》于 2001 年 6 月 15 日上映，属于 2000 年代的影片。（关于 Gadar: Ek Prem Katha；c1+；直接）
- 候选线：《Dosti: Friends Forever》（相连：《Dosti: Friends Forever》[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ A ✔
- 判定：有进展

## #4
- 追：Akshay Kumar｜c3；Sunny Deol｜c4；Suneel Darshan｜c4；Dosti Friends Forever 2005｜c1
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
  - 拿到 E1@4 [86322] Akshay Kumar 出生于 1967 年，属于 1960 年代出生的演员。（关于 Akshay Kumar；c3+；直接） ✓
- 候选线：《Dosti: Friends Forever》（相连：《Dosti: Friends Forever》[c1 c2 c3 c4]、Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]、Karan Thapar[c2]、Raj Malhotra[c2]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ A ✔
- 判定：有进展、重复核实

