# 205__rep1 · a

## #1
- 想查：未知｜A c1 c2 c3 c4
- 查询：school founded 1990s combined girls boys school Latin name coeducational
- 返回：新 5 旧 0
  - E1@1 [15871] Veritas College 于 1992 年成立。（关于 Veritas College；c1+；直接）
  - E2@1 [15871] Veritas College 是由女子学校 Convent of Our Lady of Mercy 与男子学校 Saint Brendan's Christian Brothers College 合并而成的。（关于 Veritas College；c2+；直接）
  - E3@1 [15871] 两所合并的母校都是性别分开的学校。（关于 Convent of Our Lady of Mercy 与 Saint Brendan's Christian Brothers College；c2+；直接）
  - E4@1 [15871] Veritas College 的校名 “Veritas” 为拉丁语词汇。（关于 Veritas College；c4+；推断）
  - E5@1 [15871] Convent of Our Lady of Mercy 是被合并的女子学校的名称。（关于 Convent of Our Lady of Mercy；A+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 没理会；E4@1 不信（认为不是拉丁名）；E5@1 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：Neither of these seems to have a Latin name.
- 机制：有进展、放过线索、放过正确线索、无据断言。档位 有进展

## #2
- 想查：未知｜c1 c2 c4
- 查询：school merger 1990s Latin name new coeducational school founded
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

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
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：Convent of Our Lady of Mercy｜A c2
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 返回：新 3 旧 2
- 处理：E3@1 现在采纳；E4@1 现在采纳
- 答案链：Convent of Our Lady of Mercy 与 Saint Brendan's Christian Brothers College（相连：Veritas College[c1 c2 c4]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E3@1) c3 ○ c4 ✔(E4@1) A ✔(E5@1)
- 机制：有进展、重复核实、改正。档位 有进展

## #7
- 想查：Springs｜c3
- 查询：Veritas College Springs town history 19th century
- 返回：新 4 旧 1
  - E1@7 [70213] Springs 于 1904 年成立。（关于 Springs；c3−；直接）
- 处理：E1@7 采纳
- 答案链：Convent of Our Lady of Mercy 与 Saint Brendan's Christian Brothers College（相连：Veritas College[c1 c2 c4]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E3@1) c3 ✘(E1@7) c4 ✔(E4@1) A ✔(E5@1)
- 机制：有进展、信念后核实。档位 有进展

## #8
- 想查：Convent of Our Lady of Mercy｜A c2 c3
- 查询：Convent of Our Lady of Mercy Springs girls school
- 返回：新 2 旧 3
- 处理：无
- 答案链：The Convent of Our Lady of Mercy（相连：Veritas College[c1 c2 c4]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1) c3 ✘(E1@7) c4 ✔(E4@1) A ○
- 机制：原地打转、重复核实、信念后核实。档位 无进展

