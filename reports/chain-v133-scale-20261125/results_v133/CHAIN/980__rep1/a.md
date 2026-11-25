# 980__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：movie 2000s two different backgrounds luxury poor actors born 1960s director dispute actor brother November 2023
- 返回：新 5 旧 0
  - E1@1 [34417] Donnie Darko 于 2001 年上映（关于 Donnie Darko；c1+；直接）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A
- 查询：Bollywood movie 2000s rich poor contrast actors born 1960s director dispute actor brother
- 返回：新 5 旧 0
  - E1@2 [52897] 《Baghban (2003 film)》于 2003 年上映，符合“电影在 2000 年代上映”的条件。（关于 Baghban (2003 film)；c1+；直接）
- 处理：E1@2 没理会；排除 Kuch Kuch Hota Hai（does not match the director‑actor brother dispute detail；依据 条件 c4；理由成立）
- 答案链：Gadar: Ek Prem Katha（相连：Sunny Deol[c3]、Amisha Patel[c3]、Bobby Deol[c4]、Anil Sharma[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #3
- 想查：未知｜c1 c2 c3 c4 A
- 查询：Suneel Darshan Sunny Deol brother dispute November 2023
- 返回：新 4 旧 1
  - E1@3 [91756] 片中 Karan Thapar 出生于富裕家庭，生活奢华。（关于 Dosti: Friends Forever；c2+；直接）
  - E2@3 [91756] 片中 Raj Malhotra 是孤儿，生活贫困。（关于 Dosti: Friends Forever；c2+；直接）
  - E3@3 [52770] Bobby Deol 出生于 1969 年。（关于 Bobby Deol；c3+；直接）
  - E4@3 [4427] 该电影于2001年上映，满足2000年代发行的条件。（关于 Gadar: Ek Prem Katha；c1+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 没理会
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2 c3 c4]、Suneel Darshan[c4]、Bobby Deol[c3]、Akshay Kumar[c3]、Sunny Deol[c4]、Karan Thapar[c2]、Raj Malhotra[c2]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3) c3 ✔(E3@3) c4 ○ A ✔(E1@3,E2@3)
- 机制：有进展、放过线索。档位 有进展（两遍不一致，低置信）

## #4
- 想查：未知｜c1 c2 c3 c4 A
- 查询：Akshay Kumar birth year 1967 Dosti Friends Forever 2005 Suneel Darshan Sunny Deol brother dispute
- 返回：新 2 旧 3
  - E1@4 [86322] Akshay Kumar 出生于 1967 年。（关于 Akshay Kumar；c3+；直接）
- 处理：E1@4 采纳
- 答案链：Dosti: Friends Forever（相连：Dosti: Friends Forever[c1 c2]、Akshay Kumar[c3]、Bobby Deol[c3]、Suneel Darshan[c4]、Sunny Deol[c4]、Karan Thapar[c2]、Raj Malhotra[c2]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3) c3 ✔(E1@4,E3@3) c4 ○ A ✔(E1@3,E2@3)
- 机制：有进展。档位 有进展

