# 138__rep1 · a

## #1
- 追：Character X｜c3 c4 c5 A
- 查询：movie character breaks foot wears plaster cast son of character | actor studied law college film audition same director | actor born 1967 1969 became father after age 40 film actor
  - 拿到 E1@1 [99642] 《In Son in Law》于1993年上映，早于2022年。（关于 《In Son in Law》；c1+；直接）
  - 拿到 E2@1 [4665] 如果该演员指的是电影中另一角色的演员，马修·麦康纳希曾在德克萨斯大学主修法律，并在该电影上映前为同一导演的另一部电影试镜。（关于 Matthew McConaughey；c4+；推断）
  - 拿到 E3@1 [75248] 《My Cousin Vinny》（1992）在 2022 年之前上映。（关于 《My Cousin Vinny》；c1+；直接）
  - 拿到 E4@1 [78713] The Paper Chase 于 1973 年 10 月 16 日上映，满足“电影在 2022 年之前上映”。（关于 The Paper Chase (film)；c1+；直接）
  - 拿到 E5@1 [63673] 如果角色 X 的演员是 Jay‑Z，则满足条件 c5，因为他在 40 多岁时首次成为父亲。（关于 Jay‑Z；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—（诊断：无据断言）

## #2
- 追：Character X｜c1 c2 c3 c4 c5 A
- 查询：actor born 1967 father first child after 40 years old | actor born 1969 father first child after 40 years old | movie character breaks leg foot wears cast plaster cast son
  - 拿到 E1@2 [84953] 《Walk It Off》的日期为 2022-12-02，未在 2022 年之前发布。（关于 《Walk It Off》；c1−；直接）
  - 拿到 E2@2 [54553] 《The Poltergeist Curse: Inside the Mysterious Cast Deaths and Oddities On Set》一文中指出，原版《Poltergeist》于 1982 年上映，满足电影在 2022 年前上映的条件。（关于 原版《Poltergeist》电影；c1+；直接）
  - 现在接住：E2@1
- 候选线：Matthew McConaughey（相连：Matthew McConaughey[c5 c3 c1]）；放弃 Brad Pitt（First child was born when he was 39, not after age 40；依据 条件；不成立）；放弃 Leonardo DiCaprio（Born in 1974, outside the 1967‑1969 birth‑year range；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ○ A ✔
- 判定：有进展、改正（诊断：无据断言）

## #3
- 追：Character X｜c1 c2 c3 c4 c5 A
- 查询：Matthew McConaughey born 1969 first child age 40 father | actor born 1967 first child after 40 years old father | movie son breaks foot plaster cast father
  - 拿到 E1@3 [33827] 《Show Me the Father》于2021年9月10日发布，符合在2022年前上映的条件。（关于 《Show Me the Father》；c1+；直接）
  - 拿到 E2@3 [21546] 该电影于2025年4月9日发布，未在2022年前发布。（关于 Bloat（电影）；c1−；直接）
- 候选线：Matthew McConaughey（相连：Matthew McConaughey[c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ○ A ✔
- 判定：原地打转

## #4
- 追：Character X｜c2 c3 c4 c5 A
- 查询：Matthew McConaughey film son breaks foot cast | actor studied law college auditioned film same director | movie character based on person under 15 years actor married 2003 2004
  - 拿到 E1@4 [79596] James Marsden 出生于 1973 年 9 月 18 日，不在 1966–1970 年之间。（关于 James Marsden；c5−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #5
- 追：Character X｜c1 c2 c3 c4 c5 A
- 查询：Daddy's Home 2015 son breaks foot cast | Interstellar 2014 son foot injury cast | Matthew McConaughey film son son breaks leg cast plaster
  - 拿到 E1@5 [46285] 该电影的日期为 2009‑01‑01，满足在 2022 年之前上映的条件。（关于 《Film review 90 Feet From Home》；c1+；直接） ✓
- 候选线：—；放弃 Daddy's Home（does not contain a son who breaks his foot and other required plot elements；依据 条件；成立）；放弃 Interstellar（lacks the required character relationships and law‑student actor；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #6
- 追：Character X｜c1 c2 c3 c4 c5 A
- 查询：Matthew McConaughey film 2014 2015 2016 son son injury | movie actor studied law auditioned same director film | actor married 2003 2004 child actor under 15
  - 拿到 E1@6 [42045] Katie Holmes 于 2006 年 11 月 18 日与 Tom Cruise 结婚，未在 2002‑2005 年之间。（关于 Katie Holmes；c2−；直接）
  - 拿到 E2@6 [42045] Calista Flockhart 于 2010 年 6 月 15 日与 Harrison Ford 结婚，未在 2002‑2005 年之间。（关于 Calista Flockhart；c2−；直接）
  - 拿到 E3@6 [42045] Alicia Vikander 于 2017 年 10 月与 Michael Fassbender 结婚，未在 2002‑2005 年之间。（关于 Alicia Vikander；c2−；直接）
- 候选线：—；放弃 The Lincoln Lawyer（The film does not feature a son who breaks his foot and wears a plaster cast.；依据 条件；成立）；放弃 Magic Mike（The film does not have a child character that fits the foot‑injury requirement.；依据 条件；成立）；放弃 Daddy's Home（The plot does not include a son breaking his foot and wearing a cast.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #7
- 追：Character X｜c3 A
- 查询：Daddy's Home 2015 son Luke foot injury cast | The Lincoln Lawyer 2011 son foot injury cast
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

