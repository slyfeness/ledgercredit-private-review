# 23__rep1 · b

## #1
- 追：未知｜c2 c5
- 查询：movie based on non-fiction book 2015-2022 honest cop stop scam character inspired by integrity
  - 拿到 E1@1 [9430] 该电影于 2016 年上映，符合在 2023 年或之前上映的条件。（关于 13 Hours: The Secret Soldiers of Benghazi；c1+；直接）
  - 拿到 E2@1 [9430] 该电影改编自 2014 年出版的《13 Hours》，不在 2015‑2022 的出版区间内。（关于 13 Hours: The Secret Soldiers of Benghazi；c2−；直接）
  - 拿到 E3@1 [9430] 该电影改编自 2009 年出版的《The Accidental Billionaires》，不在 2015‑2022 的出版区间内。（关于 The Social Network；c2−；直接）
  - 拿到 E4@1 [61231] 文中指出《Hit Man》是基于 Texas Monthly 的同名文章，而不是 2015‑2022 年间出版的非虚构书籍。（关于 《Hit Man》这部电影；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c2 c4 c5
- 查询：movie based on non-fiction book 2015-2022 director born 1950-1960 movie with honest cop character scam
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c2 c5
- 查询：movie based on book 2015-2022 character inspired by honest cop scam integrity
  - 拿到 E1@3 [49090] 《Anatomy of a Scandal》改编自2018年出版的小说，非非虚构作品，未满足“基于2015‑2022年出版的非虚构书籍”条件。（关于 《Anatomy of a Scandal》；c2−；推断）
  - 拿到 E2@3 [49090] 《Under the Banner of Heaven》改编自2003年出版的非虚构真案书籍，出版年份不在2015‑2022之间，未满足该条件。（关于 《Under the Banner of Heaven》；c2−；推断）
- 候选线：Spotlight
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c4 c5
- 查询：movie 2015-2023 based on book honest cop stops scam character inspired by integrity director born 1950-1960
  - 拿到 E1@4 [81137] 《The Actor (2025 film)》于2025年3月14日上映，不满足在2023年或之前上映的条件。（关于 《The Actor (2025 film)》；c1−；直接）
  - 拿到 E2@4 [81137] 《The Actor (2025 film)》改编自2010年出版的小说《Memory》，不满足改编自2015至2022年出版的非虚构书籍的条件。（关于 《The Actor (2025 film)》；c2−；直接）
  - 拿到 E3@4 [81137] 《The Actor (2025 film)》的演员名单超过6人，满足角色数超过6的条件。（关于 《The Actor (2025 film)》；c6+；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #5
- 追：Spotlight｜c1
- 查询：Spotlight movie 2015 based on book Boston Globe investigation
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #6
- 追：Spotlight｜c1
- 查询：Spotlight movie 2015 Martin Scorsese Boston Globe investigation
  - 拿到 E1@6 [13932] Martin Scorsese 出生于 1942 年，不在 1950–1960 年之间，未满足导演出生在 1950–1960 的条件。（关于 Martin Scorsese；c4−；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #7
- 追：Spotlight｜c1 c2
- 查询：Spotlight 2015 movie Michael Keaton Mark Ruffalo Tom Hanks based on book
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、坚持无据候选

## #8
- 追：Spotlight｜c1 c2 c4（限定：Boston Globe book）
- 查询：Spotlight 2015 Tom McCarthy movie based on Boston Globe book
  - 拿到 E1@8 [59368] 2024: 20 Days in Mariupol 表示该电影在 2024 年上映，未在 2023 年或之前上映。（关于 20 Days in Mariupol；c1−；直接）
  - 拿到 E2@8 [59368] 2024: American Fiction 表示该电影在 2024 年上映，未在 2023 年或之前上映。（关于 American Fiction；c1−；直接）
  - 拿到 E3@8 [59368] 2024: Maestro 表示该电影在 2024 年上映，未在 2023 年或之前上映。（关于 Maestro；c1−；直接）
  - 拿到 E4@8 [15713] 《The Town》于 2010 年上映，满足在 2023 年或之前上映的条件。（关于 The Town (2010 film)；c1+；直接）
  - 拿到 E5@8 [15713] 《The Town》演员名单超过 6 人，满足角色数超过 6 的条件。（关于 The Town (2010 film)；c6+；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c6]、non-fiction book[c2]、Boston Globe[c5]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定、坚持无据候选

## #9
- 追：Spotlight｜c1 c2
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe non-fiction book
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、non-fiction book[c2]、Boston Globe[c5]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、坚持无据候选

## #10
- 追：Spotlight｜c1 c2
- 查询：Spotlight 2015 movie film based on book
  - 拿到 E1@10 [70029] Nomadland 于 2021 年 2 月 19 日在美国首映，满足在 2023 年或之前上映的条件。（关于 Nomadland；c1+；直接）
  - 拿到 E2@10 [70029] Nomadland 改编自 Jessica Bruder 的同名书，若该书于 2017 年出版且为非虚构作品，则满足“基于 2015‑2022 年出版的非虚构书”的条件。（关于 Nomadland；c2+；推断）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、non-fiction book[c2]、Boston Globe[c5]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、坚持无据候选

## #11
- 追：Spotlight｜c1
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams director Tom McCarthy
  - 拿到 E1@11 [26549] Spotlight 于 2015 年上映，满足在 2023 年或之前上映的条件。（关于 Spotlight；c1+；直接） ✓
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、non-fiction book[c2]、Boston Globe[c5]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：有进展

## #12
- 追：Spotlight｜c2
- 查询：Spotlight movie based on non-fiction book Boston Globe
- 候选线：Spotlight（相连：Spotlight[c1 c6]、Boston Globe[c2]、non-fiction book[c3]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转

## #13
- 追：Spotlight｜c1 c2
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe non-fiction book author
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Boston Globe[c2]、non-fiction book[c3]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、重复核实

## #14
- 追：Spotlight｜c1 c2
- 查询：Spotlight 2015 film based on book Boston Globe investigative journalism movie
- 候选线：Spotlight（相连：Spotlight[c1 c2 c5 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe[c2]、non-fiction book[c3]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、重复核实

## #15
- 追：Spotlight｜c1 c4
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams Tom McCarthy director born 1950-1960
- 候选线：Spotlight（相连：Spotlight[c1 c2 c5 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe[c2]、non-fiction book[c3]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、重复核实

## #16
- 追：Spotlight｜c1 c4
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams Tom McCarthy director born
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe[c2]、non-fiction book[c3]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、重复核实

## #17
- 追：Spotlight｜c1
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe investigative journalist
- 候选线：Spotlight（相连：Boston Globe[c2]、Michael Keaton[c6]、Mark Ruffalo[c6]、Spotlight[c1 c2 c3 c4 c5 c6]、Tom McCarthy[c4]、Rachel McAdams[c6]、non-fiction book[c3]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、重复核实

## #18
- 追：Spotlight｜c1 c2；Boston Globe｜（没问）；Michael Keaton｜（没问）；Mark Ruffalo｜（没问）
- 查询：Spotlight 2015 film based on book Boston Globe movie Michael Keaton Mark Ruffalo
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、重复核实、查没问的

