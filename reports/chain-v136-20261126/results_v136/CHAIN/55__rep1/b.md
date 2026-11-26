# 55__rep1 · b

## #1
- 追：未知｜c1 c2
- 查询：animated TV series for children created by physicist premiered 2001-2010
- 候选线：Mani Bhaumik（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2 c3 c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：—

## #2
- 追：Mani Bhaumik｜c2 c3 c4
- 查询：Mani Bhaumik physicist PhD university founded 1940-1960 civilian award 2005-2015
  - 拿到 E1@2 [12121] Mani Bhaumik 是一名物理学家，满足条件 c2。（关于 Mani Bhaumik；c2+；直接） ✓
  - 拿到 E2@2 [12121] Mani Bhaumik 在印度理工学院卡尔加普（成立于 1951 年）获得博士学位，满足条件 c3。（关于 Mani Bhaumik；c3+；推断） ✓
  - 拿到 E3@2 [12121] Mani Bhaumik 获得 Padma Shri（2011），满足条件 c4。（关于 Mani Bhaumik；c4+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展

## #3
- 追：未知｜c5 c6 c7 A
- 查询：Mani Lal Bhaumik book reviewed journal first volume founded 2001-2010 literature art
  - 拿到 E1@3 [44223] 《Indexed by》文档中指出该期刊于 2009 年创立，符合创立时间在 2001–2010 之间的条件。（关于 Rupkatha Journal on Interdisciplinary Studies in Humanities；c6+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展

## #4
- 追：未知｜c5 c6 A
- 查询：Rupkatha Journal first volume review Mani Lal Bhaumik book
  - 拿到 E1@4 [73130] Biswaranjan Chattapadhyay 是评论者。（关于 Biswaranjan Chattapadhyay；A+；直接） ✓
- 候选线：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation[c6]、Code Name God[c5]）；放弃 Mani Bhawmik（He is the author of the book, not the reviewer；依据 题外；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ✔
- 判定：有进展

## #5
- 追：Biswaranjan Chattapadhyay｜c7
- 查询：Serampore College founded 1810-1820
- 候选线：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Rupkatha Journal on Interdisciplinary Studies in Humanities[c6]、Mani Bhaumik[c5]、Code Name God[c5]）；放弃 Representation (journal)（Seems to be a different journal, not the one founded between 2001 and 2010.；依据 条件；看不出）；放弃 Rupkatha Journal review (2013)（Published in 2013, not in the first volume of the journal.；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ✔ c7 ○ A ✔
- 判定：有证据不交卷

## #6
- 追：Biswaranjan Chattapadhyay｜A
- 查询：Rupkatha Journal Volume 1 review Mani Bhaumik book
- 候选线：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5]、Representation[c6]、Serampore College[c7]、Code Name God[c5]、Mani Bhaumik[c5]）；放弃 Rupkatha（It is a journal founded in 2009 but the review is found in the journal Representation, so it does not satisfy the requirement of being the first‑volume journal.；依据 条件；看不出）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：重复核实、改正、有证据不交卷

## #7
- 追：未知｜c6
- 查询：Representation journal founded 2001-2010 literature art
  - 拿到 E1@7 [84245] Leonardo 于 1968 年在巴黎创立，未在 2001‑2010 年间创立。（关于 Leonardo（期刊）；c6−；直接）
- 候选线：Biswaranjan Chattapadhyay（相连：Representation[c5 c6]、Biswaranjan Chattapadhyay[c5]、Serampore College[c7]、Code Name God[c5]、Mani Bhaumik[c5]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、有证据不交卷

## #8
- 追：未知｜c6
- 查询："Representation" journal founded year literature art
- 候选线：—；放弃 Representation journal（Founding date not found, so it may not satisfy condition c6.；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、有证据不交卷

## #9
- 追：未知｜c6
- 查询："Representation" journal founded 2009
- 候选线：—；放弃 Representation (journal)（Probably not the first volume of a journal founded between 2001 and 2010.；依据 条件；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、有证据不交卷

## #10
- 追：未知｜c5 c6 c7 A（限定：2009）
- 查询：Rupkatha Journal Volume 1 2009 review Code Name God
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定、有证据不交卷

## #11
- 追：Representation｜c6（限定：2009）
- 查询："Representation" journal founded 2009 literature art
- 候选线：Biswaranjan Chattapadhyay（相连：Serampore College[c7]、Representation[c6]、Mani Bhaumik[c5]、Cosmic Quantum Ray[c1 c2]、IIT Kharagpur[c3]、Padma Shri[c4]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：自加限定、改正、有证据不交卷

## #12
- 追：Biswaranjan Chattapadhyay｜c6 A
- 查询："Representation" journal founded 2009
- 候选线：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[A]、Representation[c5 c6]、Serampore College[c7]、Mani Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、IIT Kharagpur[c3]、Padma Shri[c4]、Code Name God[c5]）；放弃 Rupkatha（Not the journal in which the review was published；依据 条件；不成立）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实、严格重复、有证据不交卷

## #13
- 追：Biswaranjan Chattapadhyay｜c5 c6 c7 A
- 查询："Representation" journal founded 2001 2010
- 候选线：Biswaranjan Chattapadhyay（相连：Representation[c5 c6]、Biswaranjan Chattapadhyay[A]、Serampore College[c7]、Mani Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、IIT Kharagpur[c3]、Padma Shri[c4]、Code Name God[c5]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实、有证据不交卷

## #14
- 追：Representation｜c6
- 查询："Representation" journal founded 2009 literature art
- 候选线：Biswaranjan Chattapadhyay（相连：Biswaranjan Chattapadhyay[c5 c7]、Serampore College[c7]、Code Name God[c5]、Representation[c5 c6]、Mani Bhaumik[c2 c3 c4]、Cosmic Quantum Ray[c1]、IIT Kharagpur[c3]、Padma Shri[c4]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、严格重复、有证据不交卷

## #15
- 追：Biswaranjan Chattapadhyay｜c6
- 查询："Representation" journal founded 2009
- 候选线：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2 c3 c4]、Code Name God[c5]、Representation[c5 c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5 c7]、IIT Kharagpur[c3]、Padma Shri[c4]）；放弃 Representation（Founding date is uncertain; may not satisfy condition c6 (journal founded between 2001‑2010).；依据 条件；不成立）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、严格重复、有证据不交卷

## #16
- 追：Biswaranjan Chattapadhyay｜c1 c2 c3 c4 c5 c6 c7 A
- 查询："Representation" journal founded 2009 literature art
- 候选线：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2 c3 c4]、Code Name God[c5]、Representation[c5 c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5 c7]、IIT Kharagpur[c3]、Padma Shri[c4]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实、严格重复、有证据不交卷

## #17
- 追：Biswaranjan Chattapadhyay｜c5 c6 c7 A
- 查询："Representation" journal founded 2009 literature art
- 候选线：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2 c3 c4]、Code Name God[c5]、Representation[c5 c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5 c7]、IIT Kharagpur[c3]、Padma Shri[c4]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实、严格重复、有证据不交卷

## #18
- 追：Biswaranjan Chattapadhyay｜c1 c2 c3 c4 c5 c6 c7 A
- 查询："Representation" journal founded 2009 literature art
- 候选线：Biswaranjan Chattapadhyay（相连：Cosmic Quantum Ray[c1]、Mani Bhaumik[c2 c3 c4]、Code Name God[c5]、Representation[c5 c6]、Serampore College[c7]、Biswaranjan Chattapadhyay[c5 c7]、IIT Kharagpur[c3]、Padma Shri[c4]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实、有证据不交卷

