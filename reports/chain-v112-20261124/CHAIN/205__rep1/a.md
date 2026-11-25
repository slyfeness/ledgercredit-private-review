# 205__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4（限定：1990s）
- 查询：school founded 1990s combined girls boys school Latin name coeducational
- 返回：新 5 旧 0
  - E1@1 [15871] Veritas College was founded in 1992。（关于 Veritas College；c1+；直接）
  - E2@1 [15871] Veritas College 是由 Convent of Our Lady of Mercy（女子校）和 Saint Brendan's Christian Brothers College（男子校）合并而成的。（关于 Veritas College；c2+；直接）
  - E3@1 [15871] Veritas 这个校名是拉丁语单词，意为“真理”。（关于 Veritas College；c4+；直接）
  - E4@1 [15871] 合并进入 Veritas College 的女子校名为 Convent of Our Lady of Mercy。（关于 Convent of Our Lady of Mercy；c2+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 不信（认为Veritas不是拉丁名）；E4@1 没理会；排除 Veritas College（不是拉丁名；依据 条件 c4；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：Neither of these seems to have a Latin name.
- 机制：自加限定、放过线索、放过正确线索、无据断言。档位 跑偏

## #2
- 想查：未知｜c1 c2 c4
- 查询：school merger 1990s Latin name new coeducational school founded
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c4
- 查询：school Latin name merger 1990s coeducational
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c4（限定：1992‑1993）
- 查询：Latin name school merger girls boys 1992 1993
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：未知｜c4 c1
- 查询：school Latin name 1990s
- 返回：新 3 旧 2
  - E1@5 [38760] Boston Latin School 于 1635 年 4 月 23 日成立。（关于 Boston Latin School；c1−；直接）
  - E2@5 [38760] Boston Latin School 的校名是拉丁语名称。（关于 Boston Latin School；c4+；直接）
- 处理：E1@5 没理会；E2@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #6
- 想查：Convent of Our Lady of Mercy｜c2 A
- 查询：Convent of Our Lady of Mercy Saint Brendan's Christian Brothers College
- 返回：新 3 旧 2
- 处理：E1@1 现在采纳；E2@1 现在采纳；E4@1 现在采纳；E3@1 现在采纳
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c4]、Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E4@1) c3 ○ c4 ✔(E3@1) A ✔(E4@1)
- 机制：有进展、改正。档位 有进展

## #7
- 想查：Springs｜c3（限定：Springs）
- 查询：Veritas College Springs town history 19th century
- 返回：新 4 旧 1
  - E1@7 [70213] Springs 于 1904 年建立。（关于 Springs；c3−；直接）
- 处理：E1@7 采纳；排除 Springs（成立于1904，不符合19世纪后半期；依据 条件 c3；理由成立）
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c4]、Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E4@1) c3 ✘(E1@7) c4 ✔(E3@1) A ✔(E4@1)
- 机制：有进展、自加限定、信念后核实。档位 有进展

## #8
- 想查：Convent of Our Lady of Mercy｜c2 c3
- 查询：Convent of Our Lady of Mercy Springs girls school
- 返回：新 2 旧 3
- 处理：无
- 答案链：Convent of Our Lady of Mercy（相连：Veritas College[c1 c4]、Convent of Our Lady of Mercy[c2]、Saint Brendan's Christian Brothers College[c2]、Springs[c3]）
- 状态：c1 ✔(E1@1) c2 ✔(E2@1,E4@1) c3 ✘(E1@7) c4 ✔(E3@1) A ✔(E4@1)
- 无据断言：The town has a history that dates back to the establishment of Springs Mine in 1889 (second half of the 19th century)
- 机制：原地打转、重复核实、冲突不改、无据断言、信念后核实。档位 无进展

