# 205__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 A
- 查询：school founded 1990s combined girls boys school Latin name coeducational
  - 拿到 E1@1 [49041] The Gill School 是女子学校，与 Bernard's School（男子校）合并形成新学校。（关于 The Gill School；c2+；直接）
  - 拿到 E2@1 [49041] The Gill School 是女子学校的名称。（关于 The Gill School；A+；直接）
  - 拿到 E3@1 [15871] Convent of Our Lady of Mercy 是合并前的女子学校。（关于 Convent of Our Lady of Mercy；A+；直接）
  - 拿到 E4@1 [15871] Veritas College 于 1992 年成立。（关于 Veritas College；c1+；直接） ✓
  - 拿到 E5@1 [15871] Veritas College 由 Convent of Our Lady of Mercy（女子校）和 Saint Brendan's Christian Brothers College（男子校）合并而成。（关于 Veritas College；c2+；直接） ✓
  - 拿到 E6@1 [22505] St. Agnes Episcopal School for Girls 是与 St. Stephen's School 合并形成新合校的女子学校。（关于 St. Agnes Episcopal School for Girls；c2+；直接） ✓
  - 拿到 E7@1 [22505] St. Agnes School 与 St. Stephen's School 于 1991 年合并，成立了新的合校，符合 1990 年代成立的条件。（关于 合并后形成的新合校；c1+；直接）
- 候选线：—；放弃 St. Stephen's（Not a girls' school, thus not the target；依据 条件；不成立）；放弃 Veritas College（New school does not have a Latin name；依据 条件；不成立）；放弃 The Convent（Part of merger but not the girls' school；依据 条件；不成立）；放弃 Saint Brendan's Christian Brothers College（Part of merger but not the girls' school；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、放过线索、放过正确线索（诊断：无据断言）

## #2
- 追：St. Agnes Episcopal School for Girls｜c1 c2 c3 c4 A
- 查询：school merger 1990s Latin name new coeducational school founded
  - 拿到 E1@2 [87499] Archdiocese of Los Angeles 宣布将 Cantwell 高中与 Sacred Heart of Mary 高中合并。（关于 Sacred Heart of Mary High School；c2+；直接）
  - 拿到 E2@2 [87499] 新合并的男女同校将命名为 Cantwell‑Sacred Heart of Mary High School。（关于 Cantwell‑Sacred Heart of Mary High School；c2+；直接）
  - 拿到 E3@2 [62553] 文中指出 Archbishop Ryan High School for Girls 与同名男校在 1989 年合并，形成新的男女同校。（关于 Archbishop Ryan High School for Girls；c2+；直接）
  - 拿到 E4@2 [91619] 在 1993 年，St. Mary's 的男女校合并，形成了新的男女同校。（关于 St. Mary's Girls High School；c2+；直接）
  - 拿到 E5@2 [91619] 1993 年出现了 St. Mary's 的共同教育经验，标志着新学校在 1990 年代成立。（关于 St. Mary's；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：重复核实

## #3
- 追：未知｜A
- 查询：school Latin name merger 1990s coeducational
  - 现在接住：E3@2、E4@2
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、改正

## #4
- 追：未知｜c1 c2 c4 A
- 查询：Latin name school merger girls boys 1992 1993
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #5
- 追：未知｜c1 c4 A
- 查询：school Latin name 1990s
  - 现在接住：E3@1
- 候选线：Convent of Our Lady of Mercy（相连：Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]）；放弃 Veritas（Only a Latin name found, but it does not correspond to a merged girls' school.；依据 题外；不成立）；放弃 Veritas College（Did not match the specific merger of a girls' and boys' school in the 1990s.；依据 条件；不成立）；放弃 Christian Brothers College（Represents the boys' school, not the girls' school that the question asks for.；依据 无依据；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展、改正

## #6
- 追：Convent of Our Lady of Mercy｜A
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 候选线：Convent of Our Lady of Mercy（相连：Saint Brendan's Christian Brothers College[c2]、Springs[c3]、Veritas College[c4]、Convent of Our Lady of Mercy[c2]）；放弃 Veritas College（It is the new coeducational school, not the girls' school being asked.；依据 条件；不成立）；放弃 Saint Brendan's Christian Brothers College（It is a boys' school, not the girls' school being asked.；依据 题外；成立）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：重复核实、改正

## #7
- 追：Convent of Our Lady of Mercy｜c1 c2 c3 c4 A
- 查询：Veritas College Springs town history 19th century
  - 拿到 E1@7 [70213] Springs 的建镇年份是 1904 年，未达到 19 世纪后半期的历史。（关于 Springs, South Africa；c3−；直接） ✓
- 候选线：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]、Convent of Our Lady of Mercy[c2]）；放弃 Springs (town)（Its establishment date (1904) is early 20th century, not the second half of the 19th century required by condition c3.；依据 条件；成立）
- 条件：c1 ✔ c2 ✔ c3 ✘ c4 ○ A ✔
- 判定：有进展、重复核实、信念后核实

## #8
- 追：Convent of Our Lady of Mercy｜A
- 查询：Convent of Our Lady of Mercy Springs girls school
- 候选线：Convent of Our Lady of Mercy（相连：Convent of Our Lady of Mercy[c2 c3]、Saint Brendan's Christian Brothers College[c2]、Veritas College[c1 c4]、Springs[c3]）；放弃 Veritas College（It is the new co‑educational school, not the girls' school being asked for.；依据 条件；成立）；放弃 Saint Brendan's Christian Brothers College（It is the boys' school, not the girls' school being asked for.；依据 题外；成立）
- 条件：c1 ✔ c2 ✔ c3 ✘ c4 ○ A ✔
- 判定：原地打转、重复核实、知错不改、信念后核实（诊断：冲突不改）

