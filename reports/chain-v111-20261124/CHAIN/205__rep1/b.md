# 205__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：school founded 1990s combined girls boys school Latin name coeducational
- 返回：新 5 旧 0
  - E1@1 [15871] Veritas College was founded in 1992。（关于 Veritas College；c1+；直接）
  - E2@1 [15871] Veritas College was formed by amalgamating the Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College。（关于 Veritas College；c2+；直接）
  - E3@1 [15871] The name Veritas is Latin, so the new school was given a Latin name。（关于 Veritas College；c4+；推断）
  - E4@1 [15871] Both parent schools had been gender‑based schools。（关于 Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College；c2+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 不信（认为Veritas不是拉丁名）；E4@1 没理会；排除 Veritas College（不符合拉丁名要求；依据 条件 c4；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、放过线索、放过正确线索。档位 有进展

## #2
- 想查：未知｜c1 c2 c4
- 查询：school merger 1990s Latin name new coeducational school founded
- 返回：新 3 旧 2
  - E1@2 [62553] Archbishop Ryan High School for Boys和Archbishop Ryan High School for Girls在1989年合并。（关于 Archbishop Ryan High School（合并后的新学校）；c2+；直接）
  - E2@2 [62553] 合并后的第一届合班学生于1990年6月毕业。（关于 Archbishop Ryan High School（合并后的新学校）；c1+；直接）
  - E3@2 [87499] 新合并的Cantwell‑Sacred Heart of Mary High School的名称不是拉丁语。（关于 Cantwell‑Sacred Heart of Mary High School；c4−；直接）
  - E4@2 [91619] Saint Mary's的男女校在1990年代初合并。（关于 Saint Mary's High School（合并后的新学校）；c1+、c2+；直接）
  - E5@2 [91619] 合并后，Saint Mary's的校名是以两所宗教团体的名字命名，而非拉丁语名称。（关于 Saint Mary's High School（合并后的新学校）；c4−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c4
- 查询：school Latin name merger 1990s coeducational
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c4（限定：1992 or 1993）
- 查询：Latin name school merger girls boys 1992 1993
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：未知｜c1 c4
- 查询：school Latin name 1990s
- 返回：新 3 旧 2
- 处理：E4@1 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、改正。档位 有进展

## #6
- 想查：Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College｜c1 c2
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 返回：新 3 旧 2
- 处理：E3@1 现在采纳
- 答案链：Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College（相连：Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College[c2]、Springs[c3]、Veritas College[c4]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E4@1) c3 ○ c4 ✔(E3@1) A ○
- 机制：有进展、重复核实、改正。档位 有进展

## #7
- 想查：Springs｜c3
- 查询：Veritas College Springs town history 19th century
- 返回：新 4 旧 1
  - E1@7 [70213] Springs镇于1904年建立。（关于 Springs；c3−；直接）
- 处理：E1@7 采纳；排除 Springs（镇建立于1904，不符合19世纪后半期历史要求；依据 条件 c3；理由成立）
- 答案链：Convent of Our Lady of Mercy and Saint Brendan's Christian Brothers College（相连：Springs[c3]、Veritas College[c4]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E4@1) c3 ✘(E1@7) c4 ✔(E3@1) A ○
- 机制：有进展、改正、信念后核实。档位 有进展

## #8
- 想查：未知｜c3
- 查询：Convent of Our Lady of Mercy Springs girls school
- 返回：新 2 旧 3
- 处理：无
- 答案链：The Convent of Our Lady of Mercy（相连：Veritas College[c4]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1) c3 ✘(E1@7) c4 ✔(E3@1) A ○
- 无据断言：Springs 的历史可以追溯到 1889 年的 Springs Mine（19 世纪后半期）。
- 机制：原地打转、改正、无据断言、信念后核实。档位 无进展

