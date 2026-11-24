# 205__rep1 · a

## #1
- 想查：未知｜c1 c2 c4（限定：1990s, combined）
- 查询：school founded 1990s combined girls boys school Latin name coeducational
- 返回：新 5 旧 0
  - E1@1 [15871] Veritas College 于 1992 年由 Convent of Our Lady of Mercy 与 Saint Brendan's Christian Brothers College 合并而成立。（关于 Veritas College；c1+、c2+、c4+；直接）
  - E2@1 [15871] Convent of Our Lady of Mercy 在合并前是一所女子学校。（关于 Convent of Our Lady of Mercy；c2+；直接）
  - E3@1 [15871] Saint Brendan's Christian Brothers College 在合并前是一所男子学校。（关于 Saint Brendan's Christian Brothers College；c2+；直接）
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：未知｜c1 c2 c4
- 查询：school merger 1990s Latin name new coeducational school founded
- 返回：新 3 旧 2
  - E1@2 [62553] Archbishop Ryan High School for Boys和Archbishop Ryan High School for Girls在1989年合并。（关于 Archbishop Ryan High School（合并前的男女校）；c2+、c1−；直接）
  - E2@2 [62553] 合并后的Archbishop Ryan高中在1990年6月迎来了第一届合班毕业生。（关于 Archbishop Ryan High School（合并后）；c1+、c2+；直接）
  - E3@2 [87499] Cantwell High School与Sacred Heart of Mary High School合并后，新共学学校名为Cantwell‑Sacred Heart of Mary High School。（关于 Cantwell‑Sacred Heart of Mary High School；c2+、c4−；直接）
  - E4@2 [91619] Saint Mary's Boys High School和原来的Girls High School在1990年代初合并，校名改为纪念两所宗教团体的名称。（关于 Saint Mary's High School（合并后）；c1+、c2+；直接）
  - E5@2 [91619] 原Saint Mary's Girls High School在合并前是一所女子学校。（关于 Saint Mary's Girls High School；c2+；直接）
  - E6@2 [87499] Cantwell‑Sacred Heart of Mary High School的名称为英文而非拉丁语。（关于 Cantwell‑Sacred Heart of Mary High School；c4−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会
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
- 无据断言：The search results still don't give me the specific school I'm looking for.
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c4（限定：1992-1993）；计划不符
- 查询：Latin name school merger girls boys 1992 1993
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、计划不符。档位 跑偏

## #5
- 想查：未知｜c1 c4
- 查询：school Latin name 1990s
- 返回：新 3 旧 2
- 处理：E1@1 现在采纳；E2@1 现在采纳；E3@1 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展。档位 有进展

## #6
- 想查：未知｜c3
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Veritas College[c1 c2 c4]、Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@1,E2@1,E3@1) c3 ○ c4 ✔(E1@1) A ○
- 机制：—。档位 无进展

## #7
- 想查：Springs｜c3
- 查询：Veritas College Springs town history 19th century
- 返回：新 4 旧 1
  - E1@7 [70213] Springs 于 1904 年建立。（关于 Springs；c3−；直接）
- 处理：E1@7 采纳
- 答案链：—（相连：Veritas College[c1 c2 c4]、Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@1,E2@1,E3@1) c3 ✘(E1@7) c4 ✔(E1@1) A ○
- 机制：有进展、信念后核实。档位 有进展

## #8
- 想查：Convent of Our Lady of Mercy｜c2 A（限定：Springs）
- 查询：Convent of Our Lady of Mercy Springs girls school
- 返回：新 2 旧 3
- 处理：无
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@1,E2@1,E3@1) c3 ✘(E1@7) c4 ✔(E1@1) A ○
- 机制：自加限定、重复核实、信念后核实。档位 跑偏

