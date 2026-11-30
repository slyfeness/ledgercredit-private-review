# 138__rep1 · a

## #1
- 追：未知｜c3；未知｜c4；未知｜c5
- 查询：movie character breaks foot wears plaster cast son of character | actor studied law college film audition same director | actor born 1967 1969 became father after age 40 film actor
  - 拿到 E1@1 [4665] Matthew McConaughey 曾在得克萨斯大学学习法律（后改为电影专业）。（关于 Matthew McConaughey；c4+；直接）
  - 拿到 E2@1 [63673] Jay‑Z 在 2012 年迎来首个孩子，时年已超过 40 岁，符合“首次当父亲年龄在四十岁以后”。（关于 Jay‑Z；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索（诊断：无据断言）

## #2
- 追：未知｜c5（限定：1967；1969）；未知｜c5（限定：1967；1969）；未知｜c3（限定：1967；1969）
- 查询：actor born 1967 father first child after 40 years old | actor born 1969 father first child after 40 years old | movie character breaks leg foot wears cast plaster cast son
  - 拿到 E1@2 [54553] 该电影于 1982 年上映，满足“在 2022 年之前上映”。（关于 The Poltergeist (film)；c1+；直接）
  - 现在接住：E1@1
- 候选线：Matthew McConaughey（相连：Matthew McConaughey[c5 c3 c1]）；放弃 Brad Pitt（First child was born when he was 39, not after age 40；依据 条件；不成立）；放弃 Leonardo DiCaprio（Born in 1974, outside the 1967‑1969 birth‑year range；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ○ A ✔
- 判定：有进展、自加限定、改正（诊断：无据断言）

## #3
- 追：Matthew McConaughey｜c5（限定：first child age 40）；未知｜c5（限定：first child age 40）；未知｜c3（限定：first child age 40）
- 查询：Matthew McConaughey born 1969 first child age 40 father | actor born 1967 first child after 40 years old father | movie son breaks foot plaster cast father
  - 拿到 E1@3 [62537] Matthew McConaughey 出生于 1969 年，符合出生年份在 1966 与 1970 之间（不含）的条件。（关于 Matthew McConaughey；c5+；直接） ✓
  - 拿到 E2@3 [33827] 该电影于2021年9月10日发布，满足在2022年前发布的条件。（关于 《Show Me the Father》；c1+；直接）
- 候选线：Matthew McConaughey（相连：Matthew McConaughey[c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ A ✔
- 判定：有进展、自加限定

## #4
- 追：Matthew McConaughey｜c3；未知｜c4；未知｜c2
- 查询：Matthew McConaughey film son breaks foot cast | actor studied law college auditioned film same director | movie character based on person under 15 years actor married 2003 2004
  - 拿到 E1@4 [44569] Matthew McConaughey 曾在大学里主修法律专业后改为电影专业。（关于 Matthew McConaughey；c4+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #5
- 追：Daddy's Home｜c3；Interstellar｜c3；Matthew McConaughey｜c3
- 查询：Daddy's Home 2015 son breaks foot cast | Interstellar 2014 son foot injury cast | Matthew McConaughey film son son breaks leg cast plaster
  - 拿到 E1@5 [46285] 《Film review 90 Feet From Home》的日期为 2009-01-01，表明电影在 2022 年之前上映。（关于 《Film review 90 Feet From Home》；c1+；直接） ✓
- 候选线：—；放弃 Daddy's Home（does not contain a son who breaks his foot and other required plot elements；依据 条件；成立）；放弃 Interstellar（lacks the required character relationships and law‑student actor；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #6
- 追：Matthew McConaughey｜c3；未知｜c4；未知｜c2
- 查询：Matthew McConaughey film 2014 2015 2016 son son injury | movie actor studied law auditioned same director film | actor married 2003 2004 child actor under 15
- 候选线：—；放弃 The Lincoln Lawyer（The film does not feature a son who breaks his foot and wears a plaster cast.；依据 条件；成立）；放弃 Magic Mike（The film does not have a child character that fits the foot‑injury requirement.；依据 条件；成立）；放弃 Daddy's Home（The plot does not include a son breaking his foot and wearing a cast.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #7
- 追：Luke｜c3；The Lincoln Lawyer 2011｜c3
- 查询：Daddy's Home 2015 son Luke foot injury cast | The Lincoln Lawyer 2011 son foot injury cast
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：追已排除

