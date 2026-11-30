# 301__rep1 · a

## #1
- 追：未知｜c1 c3
- 查询：cyber fraud 2015 2020 royal family spouse law history LLM degree
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #2
- 追：Pawan Kumar Bansal｜c1
- 查询：Pawan Kumar Bansal cyber fraud royal family spouse
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #3
- 追：未知｜c1 c3 c4
- 查询：2023 article cyber fraud individual spouse law history LLM college firm
  - 拿到 E1@3 [54191] 文中称 Alexander 与 Valerie Beckman 于 2023 年 10 月结婚，未在 2011–2020 年间结婚。（关于 Alexander Beckman；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c2 c3
- 查询：royal family spouse born 2011 2020 marriage law degree history LLM
- 候选线：British royal family（相连：British royal family[c1 c2 c3 c4 c5 A]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #5
- 追：未知｜c1 c3 c4 c5
- 查询：individual cyber fraud 2015 2020 businessperson spouse law history LLM firm
- 候选线：British royal family（相连：Prince Harry[c1]、British royal family[c1 c2 c3 c4 c5 A]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #6
- 追：Prince Harry｜c1 c5
- 查询：Prince Harry business cyber fraud 2015 2020 Meghan Markle
  - 拿到 E1@6 [72263] Prince Harry 于 2018 年与 Meghan Markle 结婚，符合 2011–2020 年间结婚的条件。（关于 Prince Harry；c2+；直接） ✓
  - 拿到 E2@6 [72263] Meghan Markle 是美国人，未出生于任何皇室家族。（关于 Meghan Markle；A−；推断） ✓
- 候选线：British royal family（相连：Prince Harry[c1 c2 c5 A]、Meghan Markle[c3 c4 A]、British royal family[c1 c2 c3 c4 c5 A]）；放弃 another European royal family（considered as a possible match but later set aside in favor of the British royal family；依据 题外；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #7
- 追：Prince Harry｜c1；Meghan Markle｜c3
- 查询：Prince Harry business venture fraud 2015 2020 Meghan Markle degree law history
- 候选线：British royal family（相连：Prince Harry[c2 c5]、British royal family[c1 c2 c3 c4 c5 A]）；放弃 Prince Harry（His spouse does not have the required law and history degree with an LLM, so the profile does not match the clues.；依据 条件；成立）；放弃 Meghan Markle（She does not hold a degree in law and history nor an LLM, which violates condition c3.；依据 条件；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #8
- 追：未知｜c3 c4
- 查询：spouse born royal family degree law history LLM business firm name
  - 拿到 E1@8 [45947] Cherie Blair 于 1980 年与 Tony Blair 结婚，不在 2011–2020 的范围内。（关于 Cherie Blair；c2−；直接）
- 候选线：British royal family（相连：Prince Harry[A]、Meghan Markle[A]、British royal family[c1 c2 c3 c4 c5 A]）；放弃 Meghan Markle（She does not have a law and history degree with an LLM as required by the clues；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、改正

## #9
- 追：未知｜c1 c2 c3 c4
- 查询：individual cyber fraud 2015 2020 married 2018 spouse law history degree LLM firm
- 候选线：House of Windsor（相连：British royal family[A]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

