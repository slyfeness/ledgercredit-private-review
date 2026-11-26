# 669__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：born March 1915-1918 died August 1950-1953 car accident book age 16 | wrote book age 16 university degree first-class honors 1937-1940 | mother died cancer father invested hotel young person biography
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：—

## #2
- 追：未知｜c2 c6 c7 A（限定：writer author）
- 查询：died August 1950-1953 car accident writer author biography | university established December 1906-1909 Scotland university | Bachelor of Science first-class honors 1937 1938 1939 1940
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定

## #3
- 追：未知｜c2 c5 c6 c3（限定：Scottish；author）
- 查询：Scottish author died August 1951 1952 1953 car accident | university established December 1908 Scotland university | wrote book age 16 1930s author biography mother died cancer
  - 拿到 E1@3 [13709] Mbongeni Ngema 于 2023 年因车祸去世，不在 1950‑1953 年的 8 月份（关于 Mbongeni Ngema；c2−；推断）
  - 拿到 E2@3 [32788] 作者的母亲在1993年因癌症去世，作者当时还是年轻的女性。（关于 《What My Mom's Death From Cancer at 48 Taught Me About Living for the Moment》的作者；c3+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定、放过线索、沿限定走

## #4
- 追：未知｜c1 c2 c4 c5 c6 c7 A（限定：Scottish）
- 查询：Scottish author born 1915 1916 1917 1918 died August 1952 car accident | Father invested hotel son wrote book age 16 Scottish author | University established December 1908 Scotland
- 候选线：James Haldane-Dyson（相连：James Haldane-Dyson[c1 c2 c3 c4 c5 c6 c7]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定、沿限定走（诊断：无据断言）

## #5
- 追：未知｜c1 c2 c5 A（限定：Scottish）
- 查询：Scottish author 1915 1916 1917 1918 born March died August 1952 | Haldane Scottish author died car accident 1952 | James Haldane-Dyson author biography
  - 拿到 E1@5 [56979] Milne 于 1882 年出生，既不在 1915‑1918 年之间，也不在三月出生。（关于 Alan Alexander Milne；c1−；直接）
  - 拿到 E2@5 [86740] Sir Walter Scott 于 1771 年 8 月出生，不符合 1915–1918 年 3 月出生的条件。（关于 Sir Walter Scott；c1−；直接）
  - 拿到 E3@5 [34517] J. B. S. Haldane 于 1892 年 11 月 5 日出生，不在 1915‑1918 年 3 月之间。（关于 J. B. S. Haldane；c1−；直接）
  - 拿到 E4@5 [34517] J. B. S. Haldane 于 1964 年 12 月 1 日去世，既不在 1950‑1953 年 8 月之间，也不是车祸死亡。（关于 J. B. S. Haldane；c2−；直接）
  - 拿到 E5@5 [10657] Aldous Huxley 于 1894 年 7 月 26 日出生，不在 1915–1918 年 3 月之间。（关于 Aldous Leonard Huxley；c1−；直接）
  - 拿到 E6@5 [87637] Aldous Huxley 出生于 1894 年 7 月 26 日，不在 1915–1918 年的三月之间。（关于 Aldous Huxley；c1−；直接）
  - 拿到 E7@5 [87637] Aldous Huxley 于 1963 年 11 月 22 日去世，不在 1950–1953 年的八月，也不是车祸。（关于 Aldous Huxley；c2−；直接）
  - 拿到 E8@5 [61456] Rachel McCarthy James 出生在堪萨斯，而非 1915‑1918 年间的三月。（关于 Rachel McCarthy James；c1−；推断）
  - 拿到 E9@5 [61456] 她的第一本非虚构书《The Man from the Train》于 2017 年出版，显然不是她 16 岁时写的。（关于 Rachel McCarthy James；c5−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定

## #6
- 追：未知｜c2 c5 c6 c7 A
- 查询：Scottish author died August 1952 car accident biography | University of Aberdeen established December 1908 | wrote book age 16 Scottish author university 1930s
  - 拿到 E1@6 [20637] Iain Banks 于 2013 年因癌症去世，而不是在 1950–1953 年间的八月因车祸死亡。（关于 Iain Banks；c2−；直接）
  - 拿到 E2@6 [79851] University of Saskatchewan 成立于 1907 年 3 月 19 日，而非 12 月，因此不符合条件 c6（在 1906‑1909 年 12 月间成立）。（关于 University of Saskatchewan；c6−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #7
- 追：未知｜c1 c2 c6 A
- 查询：Scottish author born 1916 died August 1952 car accident | University of Dundee established December 1908
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

