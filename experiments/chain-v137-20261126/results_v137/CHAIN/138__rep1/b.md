# 138__rep1 · b

## #1
- 追：未知｜c3（限定：1967 1969）；未知｜c4（限定：1967 1969）；未知｜c5（限定：1967 1969）
- 查询：movie character breaks foot wears plaster cast son of character | actor studied law college film audition same director | actor born 1967 1969 became father after age 40 film actor
  - 拿到 E1@1 [4665] Matthew McConaughey 曾在德克萨斯大学奥斯汀分校主修法律（后改为电影），并在该电影上映前为同一导演 Richard Linklater 的另一部电影试镜。（关于 Matthew McConaughey；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：自加限定、放过线索

## #2
- 追：actor｜c5；character｜c3
- 查询：actor born 1967 father first child after 40 years old | actor born 1969 father first child after 40 years old | movie character breaks leg foot wears cast plaster cast son
  - 现在接住：E1@1
- 候选线：—；放弃 Brad Pitt（became a father at age 39, which is not after 40；依据 条件；不成立）；放弃 Leonardo DiCaprio（born in 1974, outside the 1967‑1969 birth range；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正（诊断：无据断言）

## #3
- 追：Matthew McConaughey｜c5；未知｜c5；未知｜c3
- 查询：Matthew McConaughey born 1969 first child age 40 father | actor born 1967 first child after 40 years old father | movie son breaks foot plaster cast father
  - 拿到 E1@3 [33827] 《Show Me the Father》于2021年上映，满足在2022年前上映的条件。（关于 《Show Me the Father》；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #4
- 追：Matthew McConaughey｜c3；未知｜c4；未知｜c2
- 查询：Matthew McConaughey film son breaks foot cast | actor studied law college auditioned film same director | movie character based on person under 15 years actor married 2003 2004
  - 拿到 E1@4 [44569] Matthew McConaughey 曾在得克萨斯大学奥斯汀分校主修法律，后改为电影专业。（关于 Matthew McConaughey；c4+；直接） ✓
  - 拿到 E2@4 [78953] Culkin在18岁时结婚，约在1998年，未在2002至2005年之间结婚（关于 Macaulay Culkin；c2−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #5
- 追：Daddy's Home 2015｜c3；Interstellar 2014｜c3；Matthew McConaughey｜c3
- 查询：Daddy's Home 2015 son breaks foot cast | Interstellar 2014 son foot injury cast | Matthew McConaughey film son son breaks leg cast plaster
  - 拿到 E1@5 [46285] 文档中标注的日期为 2009-01-01，表明该电影在 2022 年之前发行。（关于 《Film review 90 Feet From Home》；c1+；直接） ✓
- 候选线：—；放弃 Daddy's Home（does not match the required plot details；依据 条件；看不出）；放弃 Interstellar（does not match the required plot details；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #6
- 追：Matthew McConaughey｜c3；未知｜c4；未知｜c2
- 查询：Matthew McConaughey film 2014 2015 2016 son son injury | movie actor studied law auditioned same director film | actor married 2003 2004 child actor under 15
  - 拿到 E1@6 [8802] Gerard Butler 在法律学院学习过，符合条件 c4。（关于 Gerard Butler；c4+；推断）
- 候选线：—；放弃 The Lincoln Lawyer (2011)（Does not feature a son breaking his foot and wearing a plaster cast.；依据 条件；成立）；放弃 Magic Mike (2012)（Lacks the required character dynamics and foot‑injury subplot.；依据 条件；成立）；放弃 Daddy's Home (2015)（The son does not break his foot or wear a plaster cast in the film.；依据 条件；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #7
- 追：Daddy's Home 2015｜c3；Luke｜c3；The Lincoln Lawyer 2011｜c3
- 查询：Daddy's Home 2015 son Luke foot injury cast | The Lincoln Lawyer 2011 son foot injury cast
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、追已排除

