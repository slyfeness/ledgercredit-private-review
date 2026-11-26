# 202__rep1 · a

## #1
- 追：未知｜c1 c3
- 查询：actress European model born late 90s father political figure doctorate 1990s
  - 拿到 E1@1 [97743] Gloria-Sophie Burkandt 于 1998 年 12 月 18 日出生。（关于 Gloria-Sophie Burkandt；c1+；直接） ✓
  - 拿到 E2@1 [93743] Milla Jovovich 出生于 1975 年，不在 1990 年代后期。（关于 Milla Jovovich；c1−；直接）
  - 拿到 E3@1 [93743] 她的父亲 Bogdan Jovovich 是医生，而不是政治人物。（关于 Bogdan Jovovich；c3−；直接）
  - 拿到 E4@1 [20154] Milla Jovovich 于 1975 年出生，不符合 1990 年代后期出生的条件。（关于 Milla Jovovich；c1−；直接）
  - 拿到 E5@1 [20154] Bogdan Jovovich 是一名医学博士，而非政治人物。（关于 Bogdan Jovovich；c3−；推断）
- 候选线：Gloria-Sophie Burkandt（相连：Gloria-Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：有进展

## #2
- 追：Gloria-Sophie Burkandt｜c3；Markus Söder｜c3
- 查询：Gloria-Sophie Burkandt Markus Söder doctorate PhD 1998 1999
- 候选线：Gloria-Sophie Burkandt（相连：Born December 18, 1998[c1]、German actress and model[c1]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、German language[c4]、English language[c4]、2023 movies (unspecified)[c6]、Gloria-Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：—

## #3
- 追：Markus Söder｜c3
- 查询：Markus Söder doctorate PhD University Erlangen Nuremberg 1998 1999
- 候选线：Gloria-Sophie Burkandt（相连：Markus Söder[c3]、Born December 18, 1998[c1]、German actress and model[c1]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、German language[c4]、English language[c4]、2023 movies (unspecified)[c6]、Gloria-Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）；放弃 Markus Söder（He is not her father / does not satisfy the father condition；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转

## #4
- 追：Gloria-Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies films
- 候选线：Gloria-Sophie Burkandt（相连：Gloria-Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Born December 18, 1998[c1]、German actress and model[c1]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、German language[c4]、English language[c4]、2023 movies (unspecified)[c6]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：—

## #5
- 追：Gloria-Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies filmography career
- 候选线：Gloria-Sophie Burkandt（相连：Gloria-Sophie Burkandt[c1 c2 c3 c4]、Markus Söder[c3]、Vogue[c2]、German language[c4]、English language[c4]、Fashion brand (to be verified, launched 2004)[c5]、2023 movies (unspecified)[c6]、Born December 18, 1998[c1]、German actress and model[c1]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转

## #6
- 追：Gloria-Sophie Burkandt｜c5；Longchamp｜（没问）；Tom Ford｜（没问）；Max Mara｜（没问）；Philipp Plein｜（没问）
- 查询：Gloria-Sophie Burkandt Longchamp Tom Ford Max Mara Philipp Plein brand founded 2004
- 候选线：Gloria-Sophie Burkandt（相连：Gloria-Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、German language[c4]、English language[c4]、Fashion brand (to be verified, launched 2004)[c5]、2023 movies (unspecified)[c6]、Born December 18, 1998[c1]、German actress and model[c1]、Elle[c2]、Harper's Bazaar[c2]、Tom Ford[c5]、Philipp Plein[c5]）；放弃 Longchamp（Founded in 1985, not in 2004, so it doesn't satisfy the brand‑launch condition.；依据 条件；成立）；放弃 Max Mara（Founded in 1997, not in 2004, so it doesn't satisfy the brand‑launch condition.；依据 条件；不成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：查没问的

## #7
- 追：未知｜c5
- 查询：Longchamp founded founded 1985 1986 Tom Ford 2004 Max Mara 1997 Philipp Plein 2004
- 候选线：Gloria-Sophie Burkandt（相连：Philipp Plein[c5]、Gloria-Sophie Burkandt[c6]、Markus Söder[c3]、Vogue[c2]、German language[c4]、English language[c4]、Fashion brand (to be verified, launched 2004)[c5]、2023 movies (unspecified)[c6]、Born December 18, 1998[c1]、German actress and model[c1]、Elle[c2]、Harper's Bazaar[c2]、Tom Ford[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：—

## #8
- 追：Philipp Plein｜c5
- 查询：Philipp Plein founded 2004 brand
- 候选线：Gloria-Sophie Burkandt（相连：2023 movies (unspecified)[c6]、Philipp Plein[c5]、Gloria-Sophie Burkandt[c6]、Markus Söder[c3]、Vogue[c2]、German language[c4]、English language[c4]、Fashion brand (to be verified, launched 2004)[c5]、Born December 18, 1998[c1]、German actress and model[c1]、Elle[c2]、Harper's Bazaar[c2]、Tom Ford[c5]）；放弃 Philipp Plein（未能确认其于2004年创立，无法满足c5条件；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：—

## #9
- 追：Gloria-Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies films actor actress career
- 候选线：Gloria-Sophie Burkandt（相连：Germany[c1]、Vogue[c2]、Markus Söder[c3]、German actress and model[c4]、English language[c4]、Philipp Plein[c5]、2023 movies (unspecified)[c6]、Gloria-Sophie Burkandt[c6]、German language[c4]、Fashion brand (to be verified, launched 2004)[c5]、Born December 18, 1998[c1]、Elle[c2]、Harper's Bazaar[c2]、Tom Ford[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔
- 判定：原地打转

