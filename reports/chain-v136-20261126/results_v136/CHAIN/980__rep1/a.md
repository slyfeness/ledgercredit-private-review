# 980__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
  - 拿到 E1@1 [46052] Ben Affleck 出生于 1972 年，不在 1960 年代。（关于 Ben Affleck；c3−；直接）
  - 拿到 E2@1 [34417] Donnie Darko 于 2001 年上映（关于 Donnie Darko；c1+；直接）
  - 拿到 E3@1 [22593] 《Pachakuthira》于2006年上映，属于2000年代的电影。（关于 Pachakuthira；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c2 c3 c4 A（限定：Bollywood）
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
  - 拿到 E1@2 [96454] 《Don: The Chase Begins Again》于 2006 年上映，属于 2000 年代的电影。（关于 Don: The Chase Begins Again；c1+；直接）
  - 拿到 E2@2 [96454] 该片的情节涉及富裕的黑帮老大“Don”和普通的平民“Vijay”，两人背景截然不同。（关于 Don: The Chase Begins Again；c2+；直接）
  - 拿到 E3@2 [52897] Baghban 于 2003 年上映，满足在 2000 年代上映的条件。（关于 Baghban (2003 film)；c1+；直接）
  - 拿到 E4@2 [98469] 《Mohabbatein》于 2000 年 10 月上映，符合“2000 年代上映”的条件。（关于 《Mohabbatein》；c1+；直接）
  - 拿到 E5@2 [98469] 文中提到 2000 年出现了《Fiza》，说明该片在 2000 年代上映，符合条件。（关于 《Fiza》；c1+；直接）
- 候选线：Gadar: Ek Prem Katha（相连：Gadar: Ek Prem Katha[c1 c2 c3 c4]、Sunny Deol[c3]、Suneel Darshan[c4]、Bobby Deol[c4]）；放弃 Kuch Kuch Hota Hai（Released in 1998, not in the 2000s；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #3
- 追：Suneel Darshan｜c4；Sunny Deol｜c4
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
  - 拿到 E1@3 [91756] 《Dosti: Friends Forever》于2005年12月23日上映，满足在2000年代上映的条件。（关于 《Dosti: Friends Forever》；c1+；直接） ✓
  - 拿到 E2@3 [91756] 电影中，富裕的卡兰·塔帕尔和贫穷的拉杰·马尔霍特拉成为朋友，满足情节涉及背景悬殊的两个人。（关于 《Dosti: Friends Forever》；c2+；直接） ✓
- 候选线：《Dosti: Friends Forever》（相连：《Dosti: Friends Forever》[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：有进展

## #4
- 追：Akshay Kumar｜c3；Suneel Darshan｜c4；Sunny Deol｜c4；未知｜c1
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
  - 拿到 E1@4 [86322] Akshay Kumar 出生于 1967 年，属于 1960 年代出生。（关于 Akshay Kumar；c3+；直接） ✓
- 候选线：《Dosti: Friends Forever》（相连：Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]、Karan Thapar (wealthy character)[c2]、Raj Malhotra (poor character)[c2]、2005 (release year)[c1]、《Dosti: Friends Forever》[c1 c2]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ A ✔
- 判定：有进展

