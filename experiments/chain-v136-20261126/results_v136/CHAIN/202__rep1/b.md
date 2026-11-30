# 202__rep1 · b

## #1
- 追：未知｜c1 c3 A
- 查询：actress European model born late 90s father political figure doctorate 1990s
  - 拿到 E1@1 [97743] Gloria‑Sophie Burkandt 出生于 1998 年 12 月 18 日，属于 1990 年代后期出生。（关于 Gloria‑Sophie Burkandt；c1+；直接） ✓
  - 拿到 E2@1 [97743] 她是德国州长（Minister‑President）马克斯·索德尔（Markus Söder）的女儿，父亲是政治人物。（关于 Gloria‑Sophie Burkandt；c3+；直接） ✓
  - 拿到 E3@1 [20154] Milla Jovovich 出生于 1975 年，不在 1990 年代后期。（关于 Milla Jovovich；c1−；直接）
  - 拿到 E4@1 [20154] 她的父亲 Bogdan Jovovich 是一名医学博士，而非政治人物，也没有在 1990 年代后期获得博士学位。（关于 Milla Jovovich；c3−；直接）
  - 拿到 E5@1 [29100] Milla Jovovich 于 1975 年出生，不符合“出生于 1990 年代后期”。（关于 Milla Jovovich；c1−；推断）
  - 拿到 E6@1 [29100] 她的父亲 Bogdan Jovovich 是一名医学博士，而非截至 2023 年的政治人物，也未在 1990 年代后期获得博士学位。（关于 Milla Jovovich；c3−；推断）
- 候选线：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c5 c4]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ○ c5 ○ c6 ○ A ✔
- 判定：有进展

## #2
- 追：Gloria-Sophie Burkandt｜c3
- 查询：Gloria-Sophie Burkandt Markus Söder doctorate PhD 1998 1999
  - 拿到 E1@2 [39099] Gloria‑Sophie Burkandt 于 1998 年出生于德国巴伐利亚。（关于 Gloria-Sophie Burkandt；c1+；直接） ✓
  - 拿到 E2@2 [39099] Gloria‑Sophie Burkandt 能说德语（母语）和英语（流利），以及美式英语和英式英语。（关于 Gloria-Sophie Burkandt；c4+；直接） ✓
- 候选线：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1]、Vogue[c2]、Markus Söder[c3]、German[c4]、English[c4]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：有进展、重复核实

## #3
- 追：Markus Söder｜c3
- 查询：Markus Söder doctorate PhD University Erlangen Nuremberg 1998 1999
- 候选线：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、German[c4]、English[c4]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：—

## #4
- 追：Gloria-Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies films
- 候选线：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、German[c4]、English[c4]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：—

## #5
- 追：Gloria-Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies filmography career
- 候选线：Gloria‑Sophie Burkandt（相连：December 18, 1998 (birth year)[c1]、Vogue[c2]、Markus Söder[c3]、German[c4]、English[c4]、fashion brand launched in 2004 (to be verified)[c5]、2023 movies (to be verified)[c6]、Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：原地打转

## #6
- 追：Gloria-Sophie Burkandt｜c5
- 查询：Gloria-Sophie Burkandt Longchamp Tom Ford Max Mara Philipp Plein brand founded 2004
- 候选线：Gloria‑Sophie Burkandt（相连：Tom Ford[c5]、Philipp Plein[c5]、December 18, 1998 (birth year)[c1]、Vogue[c2]、Markus Söder[c3]、German[c4]、English[c4]、fashion brand launched in 2004 (to be verified)[c5]、2023 movies (to be verified)[c6]、Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Elle[c2]、Harper's Bazaar[c2]）；放弃 Longchamp（Brand founded in 1985, not 2004；依据 条件；不成立）；放弃 Max Mara（Brand founded in 1997, not 2004；依据 条件；不成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：—

## #7
- 追：未知｜c5
- 查询：Longchamp founded founded 1985 1986 Tom Ford 2004 Max Mara 1997 Philipp Plein 2004
- 候选线：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c5 c6]、Tom Ford[c5]、Philipp Plein[c5]、December 18, 1998 (birth year)[c1]、Vogue[c2]、Markus Söder[c3]、German[c4]、English[c4]、fashion brand launched in 2004 (to be verified)[c5]、2023 movies (to be verified)[c6]、Elle[c2]、Harper's Bazaar[c2]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：—

## #8
- 追：Philipp Plein｜c5
- 查询：Philipp Plein founded 2004 brand
- 候选线：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c5 c6]、Tom Ford[c5]、December 18, 1998 (birth year)[c1]、Vogue[c2]、Markus Söder[c3]、German[c4]、English[c4]、fashion brand launched in 2004 (to be verified)[c5]、2023 movies (to be verified)[c6]、Elle[c2]、Harper's Bazaar[c2]）；放弃 Philipp Plein（Founded date not in 2004, so does not satisfy condition c5；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：—

## #9
- 追：Gloria-Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies films actor actress career
- 候选线：Gloria‑Sophie Burkandt（相连：1998 (born December 18, 1998)[c1]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Markus Söder[c3]、German[c4]、English[c4]、Philipp Plein[c5]、2023 film projects (two movies)[c6]、Gloria‑Sophie Burkandt[c5 c6]、December 18, 1998 (birth year)[c1]、fashion brand launched in 2004 (to be verified)[c5]、2023 movies (to be verified)[c6]）；放弃 Longchamp（品牌创立于1948年，不符合2004年创立的条件 c5；依据 条件；成立）；放弃 Tom Ford（品牌于2005年推出，不符合2004年创立的条件 c5；依据 条件；成立）；放弃 Max Mara（品牌创立于1951年，不符合2004年创立的条件 c5；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：原地打转、改正

