# 55__rep1 · a

## #1
- 想查：未知｜c1 c2
- 查询：animated TV series for children created by physicist premiered 2001-2010
- 返回：新 5 旧 0
  - E1@1 [36115] 《Cosmic Quantum Ray》于2007年11月7日首次在美国播出。（关于 Cosmic Quantum Ray；c1+；直接）
  - E2@1 [36115] 《Cosmic Quantum Ray》的创作者是Mani Bhaumik。（关于 Cosmic Quantum Ray；无条件；直接）
- 处理：E1@1 采纳；E2@1 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 无据断言：该剧关于鞋盒通向第九维度和量子主题，听起来与物理学有关。
- 机制：有进展、无据断言。档位 有进展

## #2
- 想查：Mani Bhaumik｜c2 c3 c4（限定：Mani Bhaumik）
- 查询：Mani Bhaumik physicist PhD university founded 1940-1960 civilian award 2005-2015
- 返回：新 5 旧 0
  - E1@2 [12121] Mani Lal Bhaumik 是物理学家。（关于 Mani Lal Bhaumik；c2+；直接）
  - E2@2 [12121] Mani Lal Bhaumik 在印度理工学院卡尔格普尔 (IIT Kharagpur) 获得博士学位。（关于 Mani Lal Bhaumik；c3+；推断）
  - E3@2 [12121] Mani Lal Bhaumik 于2011年获得印度平民荣誉奖 Padma Shri。（关于 Mani Lal Bhaumik；c4+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #3
- 想查：未知｜c5 c6；未知｜c5 c6
- 查询：Mani Lal Bhaumik book reviewed journal first volume founded 2001-2010 literature art
- 返回：新 4 旧 1
  - E1@3 [44223] Rupkatha Journal on Interdisciplinary Studies in Humanities 于 2009 年创立。（关于 Rupkatha Journal on Interdisciplinary Studies in Humanities；c6+；直接）
  - E2@3 [44223] Rupkatha Journal on Interdisciplinary Studies in Humanities 发表关于文学、创新和艺术的批评。（关于 Rupkatha Journal on Interdisciplinary Studies in Humanities；c6+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：未知｜c5
- 查询：Rupkatha Journal first volume review Mani Lal Bhaumik book
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：Serampore College｜c7（限定：Serampore College）
- 查询：Serampore College founded 1810-1820
- 返回：新 5 旧 0
  - E1@5 [50920] Serampore College 成立于 1818 年。（关于 Serampore College；c7+；直接）
- 处理：E1@5 采纳
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：有进展、自加限定、有证据不交卷。档位 有进展

## #6
- 想查：未知｜c5 c7（限定：1）
- 查询：Rupkatha Journal Volume 1 review Mani Bhaumik book
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、有证据不交卷。档位 跑偏

## #7
- 想查：未知｜c6（限定：Representation）
- 查询：Representation journal founded 2001-2010 literature art
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、有证据不交卷。档位 跑偏

## #8
- 想查：Representation｜c6（限定：year）
- 查询："Representation" journal founded year literature art
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：自加限定、有证据不交卷。档位 跑偏

## #9
- 想查：Representation｜c6（限定：2009）；计划不符
- 查询："Representation" journal founded 2009
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、计划不符、有证据不交卷。档位 跑偏

## #10
- 想查：未知｜c5 c7（限定：2009 Code God）
- 查询：Rupkatha Journal Volume 1 2009 review Code Name God
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、有证据不交卷。档位 跑偏

## #11
- 想查：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009 literature art
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、有证据不交卷。档位 跑偏

## #12
- 想查：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、严格重复、有证据不交卷。档位 冗余

## #13
- 想查：Representation｜c6
- 查询："Representation" journal founded 2001 2010
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #14
- 想查：Representation｜c5 c6（限定：2009）
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：自加限定、原地打转、严格重复、有证据不交卷。档位 冗余

## #15
- 想查：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、严格重复、有证据不交卷。档位 冗余

## #16
- 想查：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、严格重复、有证据不交卷。档位 冗余

## #17
- 想查：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、严格重复、有证据不交卷。档位 冗余

## #18
- 想查：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 0
- 处理：无
- 答案链：—（相连：Mani Lal Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Serampore College[c7]）
- 状态：c1 ✔(E1@1) c2 ✔(E1@2) c3 ✔(E2@2) c4 ✔(E3@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ✔(E1@5) A ○
- 机制：原地打转、自加限定、有证据不交卷。档位 跑偏

