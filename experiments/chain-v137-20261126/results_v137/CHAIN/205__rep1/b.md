# 205__rep1 · b

## #1
- 追：未知｜c1 c2 c4
- 查询：school founded 1990s combined girls boys school Latin name coeducational
  - 拿到 E1@1 [49041] The Gill School 是在合并中作为女子学校的那所学校。（关于 The Gill School；c2+；直接）
  - 拿到 E2@1 [15871] Convent of Our Lady of Mercy 是被合并的女子学校（关于 Convent of Our Lady of Mercy；c2+；直接）
  - 拿到 E3@1 [22505] St. Agnes Episcopal School for Girls（1924-1991）是与 St. Stephen's School 合并形成新学校的女子学校。（关于 St. Agnes Episcopal School for Girls；c2+；直接） ✓
  - 拿到 E4@1 [22505] St. Stephen's Episcopal School for Boys（1944-1991）是与 St. Agnes School 合并形成新学校的男子学校。（关于 St. Stephen's Episcopal School for Boys；c2+；直接） ✓
  - 拿到 E5@1 [22505] St. Agnes School 与 St. Stephen's School 于 1991 年 9 月合并，成立了新的男女同校。（关于 St. Agnes School 与 St. Stephen's School 合并后形成的新学校；c1+；直接） ✓
- 候选线：—；放弃 St. Stephen's（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；不成立）；放弃 St. Agnes School（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；不成立）；放弃 Veritas College（The new school’s name is not Latin, so the merger does not meet the Latin‑name requirement.；依据 条件；不成立）；放弃 The Convent（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；不成立）；放弃 Saint Brendan's Christian Brothers College（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、放过线索、放过正确线索

## #2
- 追：未知｜c1 c2 c4
- 查询：school merger 1990s Latin name new coeducational school founded
  - 拿到 E1@2 [87499] Sacred Heart of Mary High School 是被合并的女子学校。（关于 Sacred Heart of Mary High School；c2+；直接）
  - 拿到 E2@2 [62553] Archbishop Ryan High School for Girls 与 Archbishop Ryan High School for Boys 合并，形成新的合校。（关于 Archbishop Ryan High School for Girls；c2+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、放过线索

## #3
- 追：未知｜c1 c2 c4
- 查询：school Latin name merger 1990s coeducational
  - 现在接住：E2@2
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、改正

## #4
- 追：未知｜c1 c2 c4
- 查询：Latin name school merger girls boys 1992 1993
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #5
- 追：未知｜c1 c4
- 查询：school Latin name 1990s
  - 现在接住：E2@1
- 候选线：Convent of Our Lady of Mercy（相连：Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]）；放弃 Veritas（Considered as a possible Latin name but deemed unlikely to be the girls' school；依据 无依据；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：有进展、改正

## #6
- 追：Convent of Our Lady of Mercy｜c2 A；Saint Brendan's Christian Brothers College｜c2
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 候选线：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Springs[c3]、Convent of Our Lady of Mercy[c2]）；放弃 Saint Brendan's Christian Brothers College（It is the boys' school, not the girls' school being asked for.；依据 无依据；成立）；放弃 Veritas College（It is the new co‑educational school, not the original girls' school.；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：重复核实、改正

## #7
- 追：Veritas College｜c4；Springs｜c3
- 查询：Veritas College Springs town history 19th century
- 候选线：Convent of Our Lady of Mercy（相连：Convent of Our Lady of Mercy[c2]、Veritas College[c1 c2 c4]）；放弃 Springs（The town was established in 1904, which does not meet the condition that the town’s history goes back to the second half of the 19th century.；依据 条件；看不出）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：信念后核实

## #8
- 追：Convent of Our Lady of Mercy Springs girls school｜A
- 查询：Convent of Our Lady of Mercy Springs girls school
- 候选线：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]、Convent of Our Lady of Mercy[c2]）；放弃 Veritas College（It is the new co‑educational school, not the girls' school being asked for.；依据 无依据；成立）；放弃 Saint Brendan's Christian Brothers College（It is the boys' school that merged, not the girls' school being asked for.；依据 无依据；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：原地打转、改正、信念后核实

