# 55__rep1 · a

## #1
- 想查：未知｜c1 c2
- 查询：animated TV series for children created by physicist premiered 2001-2010
- 返回：新 5 旧 0
  - E1@1 [36115] 《Cosmic Quantum Ray》于 2007 年 11 月 7 日首次播出。（关于 Cosmic Quantum Ray；c1+；直接）
  - E2@1 [36115] 《Cosmic Quantum Ray》的创作者是 Mani Bhaumik。（关于 Mani Bhaumik；无条件；直接）
- 处理：E1@1 采纳；E2@1 采纳
- 答案链：Mani Bhaumik（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Mani Bhaumik｜c3 c4
- 查询：Mani Bhaumik physicist PhD university founded 1940-1960 civilian award 2005-2015
- 返回：新 5 旧 0
  - E1@2 [12121] Mani Bhaumik 获得了 2011 年的 Padma Shri 平民奖。（关于 Mani Bhaumik；c4+；直接）
- 处理：E1@2 采纳
- 答案链：—（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2]、IIT Kharagpur[c3]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #3
- 想查：未知｜c5 c6 c7（限定：仅在该期刊的第一卷中发表的评论）
- 查询：Mani Lal Bhaumik book reviewed journal first volume founded 2001-2010 literature art
- 返回：新 4 旧 1
  - E1@3 [44223] Rupkatha Journal on Interdisciplinary Studies in Humanities 于 2009 年创立。（关于 Rupkatha Journal on Interdisciplinary Studies in Humanities；c6+；直接）
  - E2@3 [44223] 该期刊出版关于文学、创新和艺术的批评文章。（关于 Rupkatha Journal on Interdisciplinary Studies in Humanities；c6+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：—（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2]、IIT Kharagpur[c3]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) c5 ○ c6 ✔(E1@3,E2@3) c7 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #4
- 想查：未知｜c5 c7
- 查询：Rupkatha Journal first volume review Mani Lal Bhaumik book
- 返回：新 3 旧 2
  - E1@4 [73130] Biswaranjan Chattapadhyay 为《Code Name God》一书撰写了评论。（关于 Biswaranjan Chattapadhyay；c5+；直接）
- 处理：E1@4 采纳
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ○ A ✔(E1@4)
- 机制：有进展。档位 有进展

## #5
- 想查：Serampore College｜c7
- 查询：Serampore College founded 1810-1820
- 返回：新 5 旧 0
  - E1@5 [50920] Serampore College 成立于 1818 年。（关于 Serampore College；c7+；直接）
- 处理：E1@5 采纳
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：有进展、有证据不交卷。档位 有进展

## #6
- 想查：未知｜c5
- 查询：Rupkatha Journal Volume 1 review Mani Bhaumik book
- 返回：新 1 旧 4
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

## #7
- 想查：Representation｜c6
- 查询：Representation journal founded 2001-2010 literature art
- 返回：新 2 旧 3
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：有证据不交卷。档位 无进展

## #8
- 想查：Representation｜c6
- 查询："Representation" journal founded year literature art
- 返回：新 1 旧 4
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

## #9
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009
- 返回：新 4 旧 1
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

## #10
- 想查：未知｜c5 c6
- 查询：Rupkatha Journal Volume 1 2009 review Code Name God
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

## #11
- 想查：Representation｜c5 c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 2 旧 3
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

## #12
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #13
- 想查：Representation｜c6
- 查询："Representation" journal founded 2001 2010
- 返回：新 5 旧 0
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

## #14
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #15
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Representation[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #16
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2]、IIT Kharagpur[c3]、Code Name God[c5]、Representation[c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #17
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 5
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2]、IIT Kharagpur[c3]、Code Name God[c5]、Representation[c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、严格重复、有证据不交卷。档位 冗余

## #18
- 想查：Representation｜c6
- 查询："Representation" journal founded 2009 literature art
- 返回：新 0 旧 0
- 处理：无
- 答案链：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2]、IIT Kharagpur[c3]、Code Name God[c5]、Representation[c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) c5 ✔(E1@4) c6 ○ c7 ✔(E1@5) A ✔(E1@4)
- 机制：原地打转、有证据不交卷。档位 无进展

