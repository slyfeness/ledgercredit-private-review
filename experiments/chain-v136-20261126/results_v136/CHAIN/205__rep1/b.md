# 205__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 A
- 查询：school founded 1990s combined girls boys school Latin name coeducational
  - 拿到 E1@1 [49041] The Gill School 是与 St. Bernard's School for boys 合并形成新共学学校的女子学校。（关于 The Gill School；c2+；直接）
  - 拿到 E2@1 [15871] Convent of Our Lady of Mercy 是在 1992 年与 Saint Brendan's Christian Brothers College 合并形成新共学学校的女子校。（关于 Convent of Our Lady of Mercy；c2+；直接）
  - 拿到 E3@1 [15871] Veritas College 于 1992 年成立，符合“在 1990 年代成立”的条件。（关于 Veritas College；c1+；直接） ✓
  - 拿到 E4@1 [15871] 新学校的名称为 Veritas College，Veritas 为拉丁语词汇，满足“新学校拥有拉丁名称”。（关于 Veritas College；c4+；直接） ✓
  - 拿到 E5@1 [22505] St. Agnes Episcopal School for Girls (1924-1991) 是合并形成新学校的女子学校。（关于 St. Agnes Episcopal School for Girls；c2+；直接） ✓
  - 拿到 E6@1 [22505] St. Agnes School 与 St. Stephen's School 于 1991 年合并，形成新学校。（关于 St. Agnes School；c1+；直接） ✓
- 候选线：—；放弃 St. Stephen's（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；不成立）；放弃 St. Agnes School（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；不成立）；放弃 Veritas College（The new school’s name is not Latin, so the merger does not meet the Latin‑name requirement.；依据 条件；不成立）；放弃 The Convent（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；不成立）；放弃 Saint Brendan's Christian Brothers College（The merged school does not have a Latin name, so it does not satisfy the Latin‑name condition.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、放过线索、放过正确线索

## #2
- 追：未知｜A
- 查询：school merger 1990s Latin name new coeducational school founded
  - 拿到 E1@2 [87499] Sacred Heart of Mary High School 与 Cantwell High School 合并，形成新的男女合校。（关于 Sacred Heart of Mary High School；c2+；直接）
  - 拿到 E2@2 [62553] 《History of Archbishop Ryan High School》提到 “Archbishop Ryan High School for Girls” 的名称，说明它就是要找的女子学校。（关于 Archbishop Ryan High School for Girls；A+；直接）
  - 拿到 E3@2 [62553] 两所学校在 1989 年合并，形成新的男女同校。（关于 Archbishop Ryan High School for Girls 与 Archbishop Ryan High School for Boys；c2+；直接） ✓
  - 拿到 E4@2 [62553] 首届合并班级于 1990 年 6 月毕业，表明新学校在 1990 年代成立。（关于 Archbishop Ryan High School（合并后的新学校）；c1+；直接）
  - 拿到 E5@2 [91619] 原建筑被重新指定为女子高中（Girls High School），后与男校合并。（关于 Girls High School；c2+；直接）
  - 拿到 E6@2 [91619] 1993 年恢复了原有的男女同校经验，标志新学校在 1990 年代成立。（关于 St. Mary's；c1+；直接）
  - 拿到 E7@2 [91619] 男女校在 1993 年合并，形成了新的共学学校。（关于 St. Mary's；c2+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、放过线索

## #3
- 追：未知｜c1 c2 c4 A
- 查询：school Latin name merger 1990s coeducational
  - 现在接住：E2@2、E5@2
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、改正

## #4
- 追：未知｜A
- 查询：Latin name school merger girls boys 1992 1993
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #5
- 追：未知｜A
- 查询：school Latin name 1990s
  - 现在接住：E2@1
- 候选线：Convent of Our Lady of Mercy（相连：Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]）；放弃 Veritas（Considered as a possible Latin name but deemed unlikely to be the girls' school；依据 无依据；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ A ✔
- 判定：有进展、改正

## #6
- 追：Convent of Our Lady of Mercy｜A
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 候选线：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Springs[c3]、Convent of Our Lady of Mercy[c2]）；放弃 Saint Brendan's Christian Brothers College（It is the boys' school, not the girls' school being asked for.；依据 无依据；成立）；放弃 Veritas College（It is the new co‑educational school, not the original girls' school.；依据 条件；成立）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ A ✔
- 判定：改正

## #7
- 追：The Convent of Our Lady of Mercy｜c1 c2 c3 c4 A
- 查询：Veritas College Springs town history 19th century
  - 拿到 E1@7 [70213] Springs 于 1904 年建立，未追溯到 19 世纪下半叶。（关于 Springs, South Africa；c3−；直接）
  - 拿到 E2@7 [25280] 1824‑1825 年 Etienne Provost 在 Provo 河附近建立交易站，说明 Provo 的历史可追溯到 19 世纪早期，满足‘镇的历史可追溯到 19 世纪后半期’的条件。（关于 Provo；c3+；推断）
  - 拿到 E3@7 [38628] Logan 的历史可以追溯到 1859 年，属于 19 世纪下半叶。（关于 Logan；c3+；直接）
- 候选线：Convent of Our Lady of Mercy（相连：Convent of Our Lady of Mercy[c2]、Veritas College[c1 c2 c4]）；放弃 Springs（The town was established in 1904, which does not meet the condition that the town’s history goes back to the second half of the 19th century.；依据 条件；看不出）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ A ✔
- 判定：重复核实、原地打转、信念后核实

## #8
- 追：Convent of Our Lady of Mercy｜A
- 查询：Convent of Our Lady of Mercy Springs girls school
  - 拿到 E1@8 [36665] 文中提到的 Convent Bukit Nanas 是一所女子学校（修道院学校）。（关于 Convent Bukit Nanas；A+；推断）
  - 现在接住：E1@7
- 候选线：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]、Convent of Our Lady of Mercy[c2]）；放弃 Veritas College（It is the new co‑educational school, not the girls' school being asked for.；依据 无依据；成立）；放弃 Saint Brendan's Christian Brothers College（It is the boys' school that merged, not the girls' school being asked for.；依据 无依据；不成立）
- 条件：c1 ✔ c2 ✔ c3 ✘ c4 ✔ A ✔
- 判定：有进展、改正、信念后核实

