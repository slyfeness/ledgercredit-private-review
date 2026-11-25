# 202__rep1 · b

## #1
- 想查：未知｜c1 c3
- 查询：actress European model born late 90s father political figure doctorate 1990s
- 返回：新 5 旧 0
  - E1@1 [97743] Gloria‑Sophie Burkandt 出生于 1998 年 12 月 18 日，属于 1990 年代后期出生。（关于 Gloria‑Sophie Burkandt；c1+；直接）
  - E2@1 [29100] Milla Jovovich 出生于 1975 年 12 月 17 日。（关于 Milla Jovovich；c1−；直接）
  - E3@1 [29100] 她的父亲 Bogdan Jovovich 是医生，而不是截至 2023 年的政治人物，也未说明其在 1990 年代末获得博士学位。（关于 Milla Jovovich 的父亲 Bogdan Jovovich；c3−；直接）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 没理会
- 答案链：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@1)
- 机制：有进展。档位 有进展

## #2
- 想查：Gloria‑Sophie Burkandt｜c3（限定：1998 1999）
- 查询：Gloria-Sophie Burkandt Markus Söder doctorate PhD 1998 1999
- 返回：新 4 旧 1
  - E1@2 [92534] Gloria‑Sophie Burkandt 在 2022 年时 23 岁，符合出生于 1990 年代后期的条件。（关于 Gloria‑Sophie Burkandt；c1+；推断）
  - E2@2 [39099] Gloria‑Sophie Burkandt 出生于 1998 年，符合 1990 年代后期出生的条件。（关于 Gloria‑Sophie Burkandt；c1+；直接）
  - E3@2 [39099] Gloria‑Sophie Burkandt 能说德语和英语，满足会至少两种语言的条件。（关于 Gloria‑Sophie Burkandt；c4+；直接）
- 处理：E1@2 没理会；E2@2 采纳；E3@2 采纳
- 答案链：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c4]、Markus Söder[c3]、Harper's Bazaar[c2]、Longchamp[c5]、Vogue[c2]、Elle[c2]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 状态：c1 ✔(E1@1,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E2@2,E3@2)
- 机制：有进展、自加限定、放过线索、漏采证据。档位 有进展

## #3
- 想查：Gloria‑Sophie Burkandt｜c3
- 查询：Markus Söder doctorate PhD University Erlangen Nuremberg 1998 1999
- 返回：新 3 旧 2
- 处理：E1@2 现在采纳；排除 Markus Söder（He is a political figure with a doctorate but not the actress/model’s father；依据 条件 c3；理由不成立）
- 答案链：Gloria‑Sophie Burkandt（相连：fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]、Gloria‑Sophie Burkandt[c1 c2 c4]、Harper's Bazaar[c2]、Longchamp[c5]、Vogue[c2]、Elle[c2]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 机制：原地打转、放过线索、改正。档位 无进展

## #4
- 想查：Gloria‑Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies films
- 返回：新 2 旧 3
- 处理：无
- 答案链：Gloria‑Sophie Burkandt（相连：fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]、Gloria‑Sophie Burkandt[c1 c2 c4]、Harper's Bazaar[c2]、Longchamp[c5]、Vogue[c2]、Elle[c2]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 无据断言：她合作的时装品牌于 2004 年推出。
- 机制：无据断言。档位 无进展

## #5
- 想查：Gloria‑Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies filmography career
- 返回：新 1 旧 4
- 处理：无
- 答案链：Gloria‑Sophie Burkandt（相连：Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]、Gloria‑Sophie Burkandt[c1 c2 c4]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 机制：原地打转、改正。档位 无进展

## #6
- 想查：Gloria‑Sophie Burkandt｜c5
- 查询：Gloria-Sophie Burkandt Longchamp Tom Ford Max Mara Philipp Plein brand founded 2004
- 返回：新 4 旧 1
- 处理：无
- 答案链：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]、Philipp Plein[c5]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 无据断言：她合作的时尚品牌于2004年创立。
- 机制：无据断言。档位 无进展

## #7
- 想查：未知｜c5
- 查询：Longchamp founded founded 1985 1986 Tom Ford 2004 Max Mara 1997 Philipp Plein 2004
- 返回：新 1 旧 4
- 处理：无
- 答案链：Gloria‑Sophie Burkandt（相连：Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Philipp Plein[c5]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 无据断言：该品牌创立于2004年。
- 机制：无据断言。档位 无进展

## #8
- 想查：Philipp Plein｜c5
- 查询：Philipp Plein founded 2004 brand
- 返回：新 2 旧 3
- 处理：排除 Philipp Plein（founding date not 2004；依据 条件 c5；理由成立）
- 答案链：Gloria‑Sophie Burkandt（相连：Philipp Plein[c5]、Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、Markus Söder[c3]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]、Longchamp[c5]、Tom Ford[c5]、Max Mara[c5]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 机制：有进展。档位 有进展

## #9
- 想查：Gloria‑Sophie Burkandt｜c6
- 查询：Gloria-Sophie Burkandt 2023 movies films actor actress career
- 返回：新 1 旧 4
- 处理：排除 Longchamp（品牌创立于1948年，不符合条件c5（2004年创立）；依据 条件 c5；理由成立）；排除 Tom Ford（品牌于2005年推出，不符合条件c5（2004年创立）；依据 条件 c5；理由不成立）；排除 Max Mara（品牌创立于1951年，不符合条件c5（2004年创立）；依据 条件 c5；理由成立）
- 答案链：Gloria‑Sophie Burkandt（相连：Markus Söder[c3]、Philipp Plein[c5]、Vogue[c2]、Elle[c2]、Harper's Bazaar[c2]、Germany[c1]、Gloria‑Sophie Burkandt[c1 c2 c3 c4 c5 c6]、fashion magazine (2022 appearance)[c2]、fashion brand (launched 2004)[c5]、2023 movies (two films)[c6]）
- 状态：c1 ✔(E1@1,E1@2,E2@2) c2 ○ c3 ○ c4 ✔(E3@2) c5 ○ c6 ○ A ✔(E1@1,E1@2,E2@2,E3@2)
- 机制：有进展、放过线索。档位 有进展

