# 205__rep1 · b

## #1
- 想查：未知｜c1 c2 c4 A
- 查询：school founded 1990s combined girls boys school Latin name coeducational
- 返回：新 5 旧 0
  - E1@1 [49041] Bernard's School 是由 The Gill School（女子校）和 Bernard's School for boys（男子校）合并而成的合校。（关于 Bernard's School；c2+；直接）
  - E2@1 [49041] The Gill School 是女子校的名称。（关于 The Gill School；A+；直接）
  - E3@1 [15871] Veritas College 于 1992 年成立，符合在 1990 年代成立的条件。（关于 Veritas College；c1+；直接）
  - E4@1 [15871] Veritas College 是由 Convent of Our Lady of Mercy（女子校）和 Saint Brendan's Christian Brothers College（男子校）合并而成，符合由女子校和男子校合并为共学校的条件。（关于 Veritas College；c2+；直接）
  - E5@1 [15871] Convent of Our Lady of Mercy 是女子学校的名称。（关于 Convent of Our Lady of Mercy；A+；直接）
  - E6@1 [22505] 该共学学校于1991年9月成立。（关于 新成立的共学学校；c1+；直接）
  - E7@1 [22505] 该共学学校由St. Agnes女子学校和St. Stephen's男子学校合并而成。（关于 新成立的共学学校；c2+；直接）
  - E8@1 [22505] 女子学校的名称是St. Agnes Episcopal School for Girls。（关于 St. Agnes Episcopal School for Girls；A+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 采纳；E4@1 采纳；E5@1 采纳；E6@1 采纳；E7@1 采纳；E8@1 采纳；排除 St. Stephen's and St. Agnes School（没有拉丁名称；依据 条件 c4；理由成立）；排除 Veritas College（没有拉丁名称；依据 条件 c4；理由不成立）
- 答案链：—（相连：St. Agnes Episcopal School for Girls[c1 c2]、Convent of Our Lady of Mercy[c1 c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：1990年代合并时被赋予拉丁名称的学校。
- 机制：有进展、放过线索、放过正确线索、无据断言。档位 有进展

## #2
- 想查：未知｜c1 c2 c4 A
- 查询：school merger 1990s Latin name new coeducational school founded
- 返回：新 3 旧 2
  - E1@2 [87499] Cantwell‑Sacred Heart of Mary 高中是由 Cantwell 高中（男校）与 Sacred Heart of Mary 高中（女校）合并而成的男女同校。（关于 Cantwell‑Sacred Heart of Mary High School；c2+；推断）
  - E2@2 [87499] 文中提到的女子学校名为 Sacred Heart of Mary High School。（关于 Sacred Heart of Mary High School；A+；直接）
  - E3@2 [62553] Archbishop Ryan High School 于 1989 年合并成立，不在 1990 年代成立。（关于 Archbishop Ryan High School；c1−；直接）
  - E4@2 [62553] Archbishop Ryan High School 是由 Archbishop Ryan High School for Boys 与 Archbishop Ryan High School for Girls 合并而成的合校，且已实现男女同校。（关于 Archbishop Ryan High School；c2+；推断）
  - E5@2 [62553] Archbishop Ryan High School for Girls 是该女子学校的名称。（关于 Archbishop Ryan High School for Girls；A+；直接）
  - E6@2 [91619] 1993年，圣玛丽学校恢复了男女同校的教学，表明在1990年代成立了新学校。（关于 St. Mary's；c1+；直接）
  - E7@2 [91619] 男校和女校在1990年代合并，形成了新的男女同校。（关于 St. Mary's；c2+；直接）
  - E8@2 [91619] 原建筑被重新命名为 Girls High School（女子高中）。（关于 Girls High School；A+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 没理会；E8@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c4 A
- 查询：school Latin name merger 1990s coeducational
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c4 A（限定：1992 1993）
- 查询：Latin name school merger girls boys 1992 1993
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：未知｜c1 c4 A
- 查询：school Latin name 1990s
- 返回：新 3 旧 2
- 处理：无
- 答案链：Convent of Our Lady of Mercy（相连：Saint Brendan's Christian Brothers College[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ✔(E5@1)
- 机制：原地打转。档位 无进展

## #6
- 想查：Convent of Our Lady of Mercy｜c2 A
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 返回：新 3 旧 2
- 处理：排除 Veritas College（It is the new coeducational school, not the girls' school being asked.；依据 条件 A；理由成立）；排除 Saint Brendan's Christian Brothers College（It is the boys' school, not the girls' school being asked.；依据 无依据；理由成立）；排除 Springs（It is the town, not a school name.；依据 无依据；理由看不出）
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E3@1) c2 ✔(E4@1) c3 ○ c4 ○ A ✔(E5@1)
- 机制：重复核实、放过线索、改正。档位 无进展

## #7
- 想查：The Convent of Our Lady of Mercy｜A c1 c2 c3 c4
- 查询：Veritas College Springs town history 19th century
- 返回：新 4 旧 1
  - E1@7 [25280] Provo City 的历史可追溯至约 1300 年，早于 19 世纪后半期。（关于 Provo City；c3+；推断）
  - E2@7 [25280] 1850 年建造了日志校舍。（关于 日志校舍；c1−；直接）
  - E3@7 [38628] Logan 的历史可追溯到 1859 年，属于 19 世纪后半期。（关于 Logan；c3+；直接）
  - E4@7 [38628] Logan 于 1859 年首次定居，符合第二半个 19 世纪的历史。（关于 Logan；c3+；直接）
  - E5@7 [38628] Fort Logan 于 1859 年中期被规划，表明该镇的历史可追溯至 19 世纪后半期。（关于 Fort Logan；c3+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会；E5@7 没理会；排除 Springs（Town of Springs was established in 1904, not in the second half of the 19th century, so it may not satisfy condition c3.；依据 条件 c3；理由成立）
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c4]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E3@1) c2 ✔(E4@1) c3 ○ c4 ○ A ✔(E5@1)
- 机制：原地打转、重复核实、信念后核实。档位 无进展

## #8
- 想查：Convent of Our Lady of Mercy｜A
- 查询：Convent of Our Lady of Mercy Springs girls school
- 返回：新 2 旧 3
- 处理：无
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c4]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E3@1) c2 ✔(E4@1) c3 ○ c4 ○ A ✔(E5@1)
- 机制：原地打转、重复核实、信念后核实。档位 冗余

