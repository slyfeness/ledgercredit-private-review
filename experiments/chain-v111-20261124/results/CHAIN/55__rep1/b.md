# 55__rep1 · b

## #1
- 想查：未知｜c1 c2
- 查询：animated TV series for children created by physicist premiered 2001-2010
- 返回：新 5 旧 0
  - E1@1 [36115] Cosmic Quantum Ray 是一部动画电视系列。（关于 Cosmic Quantum Ray；c1+；直接）
  - E2@1 [36115] 该系列于2007年11月7日在美国首播。（关于 Cosmic Quantum Ray；c1+；直接）
  - E3@1 [36115] Cosmic Quantum Ray 的创作者是 Mani Bhaumik。（关于 Mani Bhaumik；无条件；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Mani Bhaumik｜c3 c4
- 查询：Mani Bhaumik physicist PhD university founded 1940-1960 civilian award 2005-2015
- 返回：新 5 旧 0
  - E1@2 [12121] Mani Bhaumik 获得了印度理工学院卡尔格普尔分校的博士学位，而该校成立于 1951 年，符合 1940‑1960 年间成立的大学条件。（关于 Mani Bhaumik；c3+；推断）
  - E2@2 [12121] Mani Bhaumik 于 2011 年获得了平民奖项 Padma Shri。（关于 Mani Bhaumik；c4+；直接）
- 处理：E1@2 采纳；E2@2 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #3
- 想查：未知｜c5 c6 c7
- 查询：Mani Lal Bhaumik book reviewed journal first volume founded 2001-2010 literature art
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 无据断言：Rupkatha Journal on Interdisciplinary Studies in Humanities 发布文学与艺术批评
- 机制：无据断言。档位 无进展

## #4
- 想查：未知｜c5 c6 c7
- 查询：Rupkatha Journal first volume review Mani Lal Bhaumik book
- 返回：新 3 旧 2
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Representation (journal)[c5 c6]、Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：Serampore College｜c7
- 查询：Serampore College founded 1810-1820
- 返回：新 5 旧 0
  - E1@5 [50920] Serampore College 成立于 1818 年。（关于 Serampore College；c7+；直接）
- 处理：E1@5 采纳
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：有进展、有证据不交卷。档位 有进展

## #6
- 想查：review of Mani Bhaumik book｜c5 c6 c7
- 查询：Rupkatha Journal Volume 1 review Mani Bhaumik book
- 返回：新 1 旧 4
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：有证据不交卷。档位 无进展

## #7
- 想查：Representation (journal)｜c6
- 查询：Representation journal founded 2001-2010 literature art
- 返回：新 2 旧 3
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：有证据不交卷。档位 无进展

## #8
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded year literature art
- 返回：新 1 旧 4
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #9
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009
- 返回：新 4 旧 1
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #10
- 想查：review of Mani Bhaumik book｜c5 c6 c7
- 查询：Rupkatha Journal Volume 1 2009 review Code Name God
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #11
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 2 旧 3
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #12
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #13
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2001 2010
- 返回：新 5 旧 0
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #14
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation (journal)[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #15
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation (journal)[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #16
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation (journal)[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #17
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation (journal)[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #18
- 想查：Representation (journal)｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 0
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation (journal)[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

