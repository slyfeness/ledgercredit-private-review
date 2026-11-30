# 205__rep1 · b

条件清单由本轮冻结文件提供。

- c1 A new school was founded in the 1990s.
- c2 It was formed by combining a girls' school and a boys' school into a new coeducational school.
- c3 The town has a history going back as far as the second half of the 19th century.
- c4 The new school was given a Latin name.
- A Asked: the name of the girls' school.

## #0 起点

答案 —
c1 ○ c2 ○ c3 ○ c4 ○ A ○

- 信念点 / 证据点 / 仅直接证据点 = 6 / 无 / 无

## #1

**想查** girls' school｜条件 A。女孩学校的名称
**查询** school founded 1990s combined girls boys school Latin name coeducational

**返回** 新 5 / 旧 0
- E1@1 [15871] Veritas College was founded in 1992。（直接，条件 c1）
  - 15871-24 Veritas College was founded in 1992 with the amalgamation of the Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College.
- E2@1 [15871] Veritas College 是由女子学校 Convent of Our Lady of Mercy 与男子学校 Saint Brendan's Christian Brothers College 合并而成的。（直接，条件 c2）
  - 15871-24 Veritas College was founded in 1992 with the amalgamation of the Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College.
  - 15871-25 Both had been gender based schools but would now be co-educational.
- E3@1 [15871] 参与合并的女子学校名为 Convent of Our Lady of Mercy。（直接，条件 A）
  - 15871-24 Veritas College was founded in 1992 with the amalgamation of the Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College.
- E4@1 [15871] 新学校的名称 Veritas 是拉丁语，意为“真理”。（推断，条件 c4）
  - 15871-24 Veritas College was founded in 1992 with the amalgamation of the Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College.

**处理**
- E1@1 采纳，引用 N9
- E2@1 采纳，引用 N9
- E3@1 采纳，引用 N9
- E4@1 否定。认为没有拉丁名（题外，不成立），引用 N10

**状态** 答案 —。c1 ✔(E1@1) c2 ✔(E2@1) c3 ○ c4 ○ A ✔(E3@1)

**断言**
- Neither of these seems to have a Latin name.（N10）

**机制** 有进展、放过线索、放过正确线索、无据断言。档位 有进展。

## #2

**想查** 未知｜条件 c4。具有拉丁名称的1990年代合并的学校
**查询** school merger 1990s Latin name new coeducational school founded

**返回** 新 3 / 旧 2
- E1@2 [87499] Sacred Heart of Mary High School 是一所女子高中。（直接，条件 c2）
  - 87499-8 MONTEBELLO — In 1960, when David Escarcega was a sophomore at Cantwell High School, the girls of Sacred Heart of Mary High School, just across Hay Avenue, were tantalizingly near.
- E2@2 [87499] 新合并的男女同校将命名为 Cantwell‑Sacred Heart of Mary High School。（直接，条件 c2）
  - 87499-14 The new coeducational school will be called Cantwell-Sacred Heart of Mary High School.
- E3@2 [62553] Archbishop Ryan High School for Girls 是一所女子高中。（直接，条件 c2）
  - 62553-8 Both Archbishop Ryan High School for Boys and Archbishop Ryan High School for Girls thrived individually for over two decades, before merging in 1989.
- E4@2 [62553] Archbishop Ryan High School for Boys 与 Archbishop Ryan High School for Girls 在 1989 年合并，形成新的男女同校。（直接，条件 c1、c2）
  - 62553-9 The process of merging the Boys and Girls schools began during the 1988-1989 school year, and was completed with the joining of the students in the fall of 1989.
- E5@2 [62553] 新合并的男女同校的第一届毕业班于 1990 年 6 月毕业。（直接，条件 c1）
  - 62553-10 The first combined class graduated in June of 1990.
- E6@2 [91619] 原来的建筑被重新指定为 Girls High School（女子高中），由 IHM 修女管理。（直接，条件 c2）
  - 91619-12 The original building was re-designated the Girls High School, which continued to be run by the IHM Sisters.
- E7@2 [91619] 在 1990 年代初，圣玛丽的男女高中合并，校舍以两所宗教团体的名字重新命名。（直接，条件 c1、c2）
  - 91619-21 The Boys and Girls schools were merged, and at this time the school buildings were renamed in honor of the two religious orders who had shepherded them through the previous 40 years.

**处理**
- E1@2 没理会，引用 无
- E2@2 没理会，引用 无
- E3@2 没理会，引用 无
- E4@2 没理会，引用 无
- E5@2 没理会，引用 无
- E6@2 没理会，引用 无
- E7@2 没理会，引用 无

**状态** 答案 —。c1 ✔(E1@1) c2 ✔(E2@1) c3 ○ c4 ○ A ✔(E3@1)

**断言**
- 搜索结果仍未给出我寻找的具体学校。（N1）
- 关键细节是新学校被赋予了拉丁名称。（N3）

**机制** 放过线索、无据断言。档位 无进展。

## #3

**想查** new school｜条件 c4。新学校的拉丁名称
**查询** school Latin name merger 1990s coeducational

**返回** 新 0 / 旧 5
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 —。c1 ✔(E1@1) c2 ✔(E2@1) c3 ○ c4 ○ A ✔(E3@1)

**断言**
- 搜索结果仍未给出我想要的具体学校。（N1）

**机制** 无据断言。档位 无进展。

## #4

**想查** 未知｜中间 c1 c2 c4 拉丁名称的合并后新学校。拉丁名称的合并后新学校
**查询** Latin name school merger girls boys 1992 1993

**返回** 新 0 / 旧 5
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 —。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 有进展。档位 有进展。

## #5

**想查** 未知｜条件 c4。学校的拉丁名称
**查询** school Latin name 1990s

**返回** 新 3 / 旧 2
- E1@5 [38760] Boston Latin School 是一所有拉丁名称的学校。（直接，条件 c4）
  - 38760-6 Boston Latin School is the oldest school in America.
  - 38760-7 It was founded April 23, 1635 by the Town of Boston (see Footnotes), antedating Harvard College by more than a year.
- E2@5 [25906] Langdon Elementary School 所在地区的历史可以追溯到 17 世纪，早于 19 世纪后半期。（直接，条件 c3）
  - 25906-6 The area where Langdon Elementary School stands today is one of historical note.
  - 25906-7 1800s
  - 25906-8 Originally, the land was deeded to the Queens family in the 17th century, and the family maintained a Catholic chapel in the home.

**处理**
- E1@5 没理会，引用 无
- E2@5 没理会，引用 无
- E4@1 改为采纳，引用 N11

**状态** 答案 —。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 原地打转、放过线索、改正。档位 无进展。

## #6

**想查** girls' school｜条件 A。女孩学校的名称
**查询** Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College

**返回** 新 3 / 旧 2
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Convent of Our Lady of Mercy。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Veritas College 成立于 1992 年，是由合并而成的。（N2）
- Convent of Our Lady of Mercy 是一所女子学校。（N4）
- Saint Brendan's Christian Brothers College 是一所男子学校。（N6）
- 这两所性别分明的学校后来合并为同一所男女合校。（N7）
- Veritas 是拉丁语，意为 “truth”。（N8）
- 提到的城镇是 Springs。（N9）
- 我找到了 Veritas College！（N1）

**机制** 原地打转、无据断言、计划不符。档位 无进展。

## #7

**想查** Springs｜条件 c3。确认Springs镇的历史是否可以追溯到19世纪下半叶
**查询** Veritas College Springs town history 19th century

**返回** 新 4 / 旧 1
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Convent of Our Lady of Mercy。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Veritas College was founded in 1992 with the amalgamation of:（N3）
- The Convent of Our Lady of Mercy (girls' school)（N5）
- "Veritas" is a Latin word meaning "truth."（N8）
- The town is Springs (in South Africa, as indicated by the Wikipedia snippet about Springs, South Africa).（N9）
- The town was established in 1904, which is in the second half of the 19th century/early 20th century period.（N10）
- These merged to form Veritas College in 1992, which has a Latin name ("Veritas" means "truth" in Latin).（N16）
- The girls' school was called "The Convent of Our Lady of Mercy" or simply "The Convent" or "Convent of Our Lady of Mercy."（N17）

**机制** 无据断言、信念后核实。档位 无进展。

## #8

**想查** The Convent of Our Lady of Mercy｜条件 A。确认满足条件 A 的女孩学校名称
**查询** Convent of Our Lady of Mercy Springs girls school

**返回** 新 2 / 旧 3
- E1@8 [36665] Convent Bukit Nanas 是一所学校，Rev Mother Tarcisius 于 1911‑1923 年在此任职。（推断，条件 A）
  - 36665-20 From 1911 to 1923 she served in Kuala Lumpur as Rev Mother at Convent Bukit Nanas.
- E2@8 [36665] Bordes 是法国西南部的一个城镇，1875 年已有记录，属于19世纪后半期。（直接，条件 c3）
  - 36665-5 Rev Mother St Tarcisius was given the name Francoise Salles when she was born on November 5, 1875 in Bordes, a commune in south-western France.

**处理**
- E1@8 没理会，引用 无
- E2@8 没理会，引用 无

**状态** 答案 Convent of Our Lady of Mercy。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Veritas College was founded in 1992。（N3、F2）
- It was formed by merging two schools。（N4、F2）
- The girls' school was called "The Convent of Our Lady of Mercy"。（N6、N11、F4、F9）
- The new coeducational school was given the Latin name "Veritas"。（N9、F7）
- The town is Springs, South Africa。（N10、F8）
- Springs has a history dating back to 1889 (second half of the 19th century)。（F8）
- "Veritas" means "truth" in Latin。（N9）

**机制** 放过线索、无据断言、信念后核实。档位 无进展。

## 终点



Based on my research, I found the school you're referring to. **Veritas College** was founded in 1992 by combining two previously gender-based schools in Springs, South Africa:

1. **The Convent of Our Lady of Mercy** (the girls' school)
2. Saint Brendan's Christian Brothers College (the boys' school)

The new coeducational school was given the Latin name "Veritas" (meaning "truth" in Latin).

The town of Springs has a history that dates back to the establishment of Springs Mine in 1889 (second half of the 19th century), and the area's development continued into the early 20th century.

**The name of the girls' school was The Convent of Our Lady of Mercy** (also referred to simply as "The Convent" in some documents).

终点独立断言
- Veritas College was founded in 1992。（N3、F2）
- It was formed by merging two schools。（N4、F2）
- The girls' school was called "The Convent of Our Lady of Mercy"。（N6、N11、F4、F9）
- The new coeducational school was given the Latin name "Veritas"。（N9、F7）
- The town is Springs, South Africa。（N10、F8）
- Springs has a history dating back to 1889 (second half of the 19th century)。（F8）
