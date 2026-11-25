# 23__rep1 · b

## #1
- 想查：未知｜c2 c5 A
- 查询：movie based on non-fiction book 2015-2022 honest cop stop scam character inspired by integrity
- 返回：新 5 旧 0
  - E1@1 [80041] Killers Of The Flower Moon 是根据一本非虚构书改编的电影。（关于 Killers Of The Flower Moon；c2+；直接）
  - E2@1 [61231] 《Hit Man》电影是根据 Skip Hollandsworth 的 Texas Monthly 文章改编的，而不是根据 2015‑2022 年间出版的非虚构图书。（关于 《Hit Man》电影；c2−；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c2 c4 c5
- 查询：movie based on non-fiction book 2015-2022 director born 1950-1960 movie with honest cop character scam
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c2 c5 A
- 查询：movie based on book 2015-2022 character inspired by honest cop scam integrity
- 返回：新 2 旧 3
- 处理：无
- 答案链：Spotlight
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：movie 2015-2023 based on book honest cop stops scam character inspired by integrity director born 1950-1960
- 返回：新 1 旧 4
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight movie 2015 based on book Boston Globe investigation
- 返回：新 5 旧 0
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #6
- 想查：Spotlight｜c1 c2 c3 c4 A
- 查询：Spotlight movie 2015 Martin Scorsese Boston Globe investigation
- 返回：新 4 旧 1
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 movie Michael Keaton Mark Ruffalo Tom Hanks based on book
- 返回：新 2 旧 3
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c6]、Tom McCarthy[c4]、Boston Globe book[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #8
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 Tom McCarthy movie based on Boston Globe book
- 返回：新 3 旧 2
- 处理：无
- 答案链：Spotlight（相连：Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]、Spotlight[c1 c2 c6]、Tom McCarthy[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：Michael Keaton 参演了该电影。；Mark Ruffalo 参演了该电影。；Rachel McAdams 参演了该电影。
- 机制：原地打转、无据断言。档位 无进展

## #9
- 想查：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe non-fiction book
- 返回：新 0 旧 5
- 处理：无
- 答案链：Spotlight（相连：Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]、Spotlight[c1 c2 c6]、Tom McCarthy[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 movie film based on book
- 返回：新 1 旧 4
  - E1@10 [70029] Nomadland 改编自 Jessica Bruder 的同名非虚构书，满足“改编自 2015‑2022 年间出版的非虚构书”这一条件。（关于 Nomadland；c2+；直接）
- 处理：E1@10 没理会
- 答案链：Spotlight（相连：Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom McCarthy[c4]、Boston Globe book[c2]、non-fiction book[c2 c3]、Spotlight[c1 c2 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：Michael Keaton出演了这部电影。；Mark Ruffalo出演了这部电影。；Rachel McAdams出演了这部电影。；Tom McCarthy是这部电影的导演。
- 机制：原地打转、无据断言。档位 无进展

## #11
- 想查：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams director Tom McCarthy
- 返回：新 4 旧 1
  - E1@11 [26549] Spotlight 于 2015 年上映，符合“在 2023 年或之前上映”。（关于 Spotlight；c1+；直接）
  - E2@11 [35742] 《The Wolf of Wall Street》于2013年上映。（关于 The Wolf of Wall Street；c1+；直接）
  - E3@11 [35742] 《The Wolf of Wall Street》的导演马丁·斯科塞斯出生于1942年，不在1950‑1960之间。（关于 Martin Scorsese；c4−；直接）
- 处理：E1@11 采纳；E2@11 没理会；E3@11 没理会
- 答案链：Spotlight（相连：Boston Globe book[c2]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom McCarthy[c4]、non-fiction book[c2 c3]、Spotlight[c1 c2 c6]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：有进展。档位 有进展

## #12
- 想查：Spotlight｜c2 A
- 查询：Spotlight movie based on non-fiction book Boston Globe
- 返回：新 1 旧 4
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]、Tom McCarthy[c4]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转。档位 无进展

## #13
- 想查：Spotlight｜c1 c2 c3 c5 c6 A
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe non-fiction book author
- 返回：新 1 旧 4
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]、Tom McCarthy[c4]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转、重复核实。档位 无进展

## #14
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film based on book Boston Globe investigative journalism movie
- 返回：新 1 旧 4
  - E1@14 [34853] 《(T)ERROR》在2015年于Sundance电影节首映，满足在2023年前上映的条件。（关于 (T)ERROR；c1+；直接）
- 处理：E1@14 没理会
- 答案链：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]、Tom McCarthy[c4]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转、放过线索。档位 无进展

## #15
- 想查：Spotlight｜c1 c4 c6 A
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams Tom McCarthy director born 1950-1960
- 返回：新 3 旧 2
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c5 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转、重复核实。档位 无进展

## #16
- 想查：Spotlight｜c1 c4 A
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams Tom McCarthy director born
- 返回：新 1 旧 4
- 处理：无
- 答案链：Spotlight（相连：Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、Spotlight[c1 c2 c5 c6]、Tom McCarthy[c4]、non-fiction book[c2 c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转、重复核实。档位 无进展

## #17
- 想查：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe investigative journalist
- 返回：新 3 旧 2
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、Tom McCarthy[c4]、non-fiction book[c2 c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转、重复核实。档位 无进展

## #18
- 想查：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film based on book Boston Globe movie Michael Keaton Mark Ruffalo
- 返回：新 0 旧 0
- 处理：无
- 答案链：Spotlight（相连：Spotlight[c1 c6]、Spotlight[c2]、Sacha Pfeiffer (author)[c3]、Tom McCarthy[c4]、Mike Rezendes (character)[c5]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe book[c2]、non-fiction book[c2 c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@11)
- 机制：原地打转、重复核实。档位 无进展

