# 980__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
- 返回：新 5 旧 0
  - E1@1 [46052] Ben Affleck 出生于 1972 年，不在 1960 年代出生。（关于 Ben Affleck；c3−；直接）
  - E2@1 [46052] 《Good Will Hunting》于 1997 年上映，不在 2000 年代。（关于 《Good Will Hunting》；c1−；直接）
  - E3@1 [22593] 《Pachakuthira》于2006年上映，满足在2000年代发布的条件。（关于 Pachakuthira；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A（限定：Bollywood）
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
- 返回：新 5 旧 0
  - E1@2 [96454] 《Don: The Chase Begins Again》于2006年上映，满足在2000年代上映的条件。（关于 Don: The Chase Begins Again；c1+；直接）
  - E2@2 [96454] 《Mujhse Dosti Karoge》于2002年上映，满足在2000年代上映的条件。（关于 Mujhse Dosti Karoge；c1+；直接）
  - E3@2 [52897] Baghban 于 2003 年上映，满足在 2000 年代上映的条件。（关于 Baghban (2003 film)；c1+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；排除 Kuch Kuch Hota Hai（Released in 1998, not in the 2000s；依据 条件 c1；理由成立）
- 答案链：Gadar: Ek Prem Katha（相连：Gadar: Ek Prem Katha[c1 c2 c3 c4]、Sunny Deol[c3]、Suneel Darshan[c4]、Bobby Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：Suneel Darshan｜c4；Sunny Deol｜c4
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
- 返回：新 4 旧 1
- 处理：无
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Bobby Deol[c3]、Akshay Kumar[c3]、Suneel Darshan[c4]、Sunny Deol[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

## #4
- 想查：Akshay Kumar｜c3；Suneel Darshan｜c4；Sunny Deol｜c4；未知｜c1
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
- 返回：新 2 旧 3
  - E1@4 [86322] Akshay Kumar 出生于 1967 年 9 月 9 日，满足出生于 1960 年代的条件。（关于 Akshay Kumar；c3+；直接）
- 处理：E1@4 采纳
- 答案链：Dosti: Friends Forever（相连：Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]、Karan Thapar (wealthy character)[c2]、Raj Malhotra (poor character)[c2]、2005 (release year)[c1]、Dosti: Friends Forever[c1 c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ A ○
- 机制：有进展。档位 有进展

