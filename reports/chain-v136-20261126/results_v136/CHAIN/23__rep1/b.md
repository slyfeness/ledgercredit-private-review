# 23__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：movie based on non-fiction book 2015-2022 honest cop stop scam character inspired by integrity
  - 拿到 E1@1 [9430] 《13 Hours》改编自 2014 年出版的《13 Hours》，因此不满足条件 c2（书籍出版年份不在 2015‑2022 之间）。（关于 《13 Hours》；c2−；直接）
  - 拿到 E2@1 [9430] 《社交网络》改编自 2009 年出版的《The Accidental Billionaires》，因此不满足条件 c2（书籍出版年份不在 2015‑2022 之间）。（关于 《社交网络》；c2−；直接）
  - 拿到 E3@1 [9430] 《大空头》改编自 2010 年出版的《The Big Short》，因此不满足条件 c2（书籍出版年份不在 2015‑2022 之间）。（关于 《大空头》；c2−；直接）
  - 拿到 E4@1 [61231] 《Hit Man》于 2024 年 6 月 7 日在 Netflix 上发布，超过了 2023 年的限制。（关于 《The True Story Behind Hit Man Starring Glen Powell》的电影《Hit Man》；c1−；直接）
  - 拿到 E5@1 [61231] 《Hit Man》的剧本基于 Texas Monthly 的同名文章，而不是 2015–2022 年间出版的非虚构书籍。（关于 《Hit Man》；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c2 c4 c5 A
- 查询：movie based on non-fiction book 2015-2022 director born 1950-1960 movie with honest cop character scam
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c2 c5
- 查询：movie based on book 2015-2022 character inspired by honest cop scam integrity
- 候选线：Spotlight
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：movie 2015-2023 based on book honest cop stops scam character inspired by integrity director born 1950-1960
  - 拿到 E1@4 [81137] 《The Actor (2025 film)》于2025年3月14日上映。（关于 《The Actor (2025 film)》；c1−；直接）
  - 拿到 E2@4 [81137] 《The Actor (2025 film)》改编自2010年出版的小说《Memory》。（关于 《The Actor (2025 film)》；c2−；直接）
  - 拿到 E3@4 [81137] 《The Actor (2025 film)》的演员名单超过6人。（关于 《The Actor (2025 film)》；c6+；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight movie 2015 based on book Boston Globe investigation
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #6
- 追：Spotlight｜A（限定：Martin Scorsese）
- 查询：Spotlight movie 2015 Martin Scorsese Boston Globe investigation
  - 拿到 E1@6 [21511] Martin Scorsese 出生于 1942 年，不在 1950–1960 年之间。（关于 Martin Scorsese；c4−；推断）
  - 拿到 E2@6 [13932] Martin Scorsese 出生于 1942 年，不在 1950–1960 年之间，故不满足导演出生年份条件。（关于 Martin Scorsese；c4−；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：自加限定

## #7
- 追：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 movie Michael Keaton Mark Ruffalo Tom Hanks based on book
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Michael Keaton[c6]、Mark Ruffalo[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、坚持无据候选

## #8
- 追：未知｜c1 c2 c3 c4 c5 c6 A（限定：Tom McCarthy）
- 查询：Spotlight 2015 Tom McCarthy movie based on Boston Globe book
  - 拿到 E1@8 [15713] 《The Town (2010 film)》于 2010 年在美国上映，满足在 2023 年或之前上映的条件。（关于 The Town (2010 film)；c1+；直接）
  - 拿到 E2@8 [15713] 《The Town (2010 film)》改编自 Chuck Hogan 的小说《Prince of Thieves》，而非 2015‑2022 年出版的非虚构书籍。（关于 The Town (2010 film)；c2−；推断）
  - 拿到 E3@8 [15713] 《The Town (2010 film)》的主演名单包括至少 8 位演员，满足角色数超过 6 的条件。（关于 The Town (2010 film)；c6+；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c6]、non-fiction book[c2]、Boston Globe[c5]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定、放过线索、坚持无据候选

## #9
- 追：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe non-fiction book
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、non-fiction book[c2]、Boston Globe[c5]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、坚持无据候选

## #10
- 追：未知｜c1 c2 A
- 查询：Spotlight 2015 movie film based on book
  - 拿到 E1@10 [70029] Nomadland 基于 Jessica Bruder 的同名书（该书为非虚构作品，出版于 2015‑2022 年之间）（关于 Nomadland；c2+；推断）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、non-fiction book[c2]、Boston Globe[c5]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索、坚持无据候选

## #11
- 追：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams director Tom McCarthy
  - 拿到 E1@11 [26549] Spotlight 于 2015 年上映，满足电影在 2023 年或之前上映的条件。（关于 Spotlight；c1+；直接） ✓
  - 拿到 E2@11 [35742] 《The Wolf of Wall Street》于 2013 年上映，满足在 2023 年或之前上映的条件。（关于 The Wolf of Wall Street；c1+；直接）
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
- 追：Spotlight｜c1 c2 c3 c6 A
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe non-fiction book author
- 候选线：Spotlight（相连：Spotlight[c1 c2 c3 c4 c5 c6]、Boston Globe[c2]、non-fiction book[c3]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、重复核实

## #14
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film based on book Boston Globe investigative journalism movie
  - 拿到 E1@14 [34853] 《(T)ERROR》于2015年在圣丹斯电影节首映，符合在2023年前上映的条件。（关于 (T)ERROR；c1+；直接）
- 候选线：Spotlight（相连：Spotlight[c1 c2 c5 c6]、Tom McCarthy[c4]、Michael Keaton[c6]、Mark Ruffalo[c6]、Rachel McAdams[c6]、Boston Globe[c2]、non-fiction book[c3]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转、放过线索

## #15
- 追：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 Michael Keaton Mark Ruffalo Rachel McAdams Tom McCarthy director born 1950-1960
  - 拿到 E1@15 [46052] 本篇文档显示本杰明·阿弗莱克出生于 1972 年，不在 1950–1960 年之间，故不满足导演出生在 1950–1960 的条件。（关于 Ben Affleck；c4−；直接）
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
- 追：Spotlight｜A
- 查询：Spotlight 2015 film Michael Keaton Mark Ruffalo Rachel McAdams Boston Globe investigative journalist
  - 拿到 E1@17 [34034] Bombshell 于 2019 年 12 月 13 日在美国上映。（关于 Bombshell；c1+；直接）
  - 拿到 E2@17 [34034] Bombshell 是根据福克斯新闻女性的真实经历改编，而不是基于一本非虚构书。（关于 Bombshell；c2−；直接）
  - 拿到 E3@17 [34034] Bombshell 的演员名单包括至少八位角色。（关于 Bombshell；c6+；直接）
  - 拿到 E4@17 [77135] The Fifth Estate 于 2013 年上映，满足“在 2023 年或之前上映”。（关于 The Fifth Estate；c1+；直接）
  - 拿到 E5@17 [77135] The Fifth Estate 改编自 2011 年出版的《Inside WikiLeaks》，不在 2015‑2022 年间出版的非虚构书籍范围内。（关于 The Fifth Estate；c2−；直接）
  - 拿到 E6@17 [77135] 影片的主演名单包含至少七位演员（Benedict Cumberbatch、Daniel Brühl、Anthony Mackie、David Thewlis、Alicia Vikander、Stanley Tucci、Laura Linney），满足“角色数超过 6”。（关于 The Fifth Estate；c6+；直接）
- 候选线：Spotlight（相连：Boston Globe[c2]、Michael Keaton[c6]、Mark Ruffalo[c6]、Spotlight[c1 c2 c3 c4 c5 c6]、Tom McCarthy[c4]、Rachel McAdams[c6]、non-fiction book[c3]、Tom Hanks[c6]、book[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转

## #18
- 追：Spotlight｜c1 c2 c3 c4 c5 c6 A
- 查询：Spotlight 2015 film based on book Boston Globe movie Michael Keaton Mark Ruffalo
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、重复核实

