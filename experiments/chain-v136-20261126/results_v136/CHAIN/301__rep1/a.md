# 301__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：cyber fraud 2015 2020 royal family spouse law history LLM degree
  - 拿到 E1@1 [73646] Lady Diana Spencer 是查尔斯王子的配偶，她出生于斯宾塞家族。（关于 Lady Diana Spencer；A+；直接）
  - 拿到 E2@1 [73646] Camilla Parker Bowles 是查尔斯王子的配偶，她出生于帕克·鲍尔斯家族。（关于 Camilla Parker Bowles；A+；直接）
  - 拿到 E3@1 [73646] Sarah Ferguson 是安德鲁王子的配偶，她出生于弗格森家族。（关于 Sarah Ferguson；A+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #2
- 追：Pawan Kumar Bansal｜c1 c2 c3 c4 c5 A
- 查询：Pawan Kumar Bansal cyber fraud royal family spouse
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #3
- 追：未知｜A
- 查询：2023 article cyber fraud individual spouse law history LLM college firm
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：royal family spouse born 2011 2020 marriage law degree history LLM
  - 拿到 E1@4 [22998] 威廉于2011年结婚，符合2011‑2020年的范围。（关于 Prince William；c2+；直接）
  - 拿到 E2@4 [22998] 威廉在2018年有了孩子，符合2015‑2021年的范围。（关于 Prince William；c5+；直接）
  - 拿到 E3@4 [22998] 查尔斯于2005年与卡米拉结婚，不在2011‑2020之间。（关于 King Charles III；c2−；直接）
  - 拿到 E4@4 [47371] Harry 是英国皇室成员（British royal family）（关于 Prince Harry；A+；推断）
- 候选线：British royal family（相连：British royal family[c1 c2 c3 c4 c5 A]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：British royal family｜c1 c2 c3 c4 c5 A
- 查询：individual cyber fraud 2015 2020 businessperson spouse law history LLM firm
  - 现在接住：E4@4
- 候选线：British royal family（相连：Prince Harry[c1]、British royal family[c1 c2 c3 c4 c5 A]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #6
- 追：Prince Harry｜c1 c2 A
- 查询：Prince Harry business cyber fraud 2015 2020 Meghan Markle
  - 拿到 E1@6 [24878] Prince Harry 与 Meghan Markle 已婚（关于 Prince Harry；c2+；推断） ✓
  - 拿到 E2@6 [72263] Prince Harry 与 Meghan Markle 于 2018 年 5 月在温莎城堡结婚，符合 2011–2020 年间结婚的条件。（关于 Prince Harry；c2+；直接） ✓
  - 拿到 E3@6 [72263] Meghan Markle 是美国演员，未出生于任何皇室家族。（关于 Meghan Markle；A−；推断） ✓
- 候选线：British royal family（相连：Prince Harry[c1 c2 c5 A]、Meghan Markle[c3 c4 A]、British royal family[c1 c2 c3 c4 c5 A]）；放弃 another European royal family（considered as a possible match but later set aside in favor of the British royal family；依据 题外；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #7
- 追：Prince Harry｜c1 c2 c3 c4 c5 A
- 查询：Prince Harry business venture fraud 2015 2020 Meghan Markle degree law history
- 候选线：British royal family（相连：Prince Harry[c2 c5]、British royal family[c1 c2 c3 c4 c5 A]）；放弃 Prince Harry（His spouse does not have the required law and history degree with an LLM, so the profile does not match the clues.；依据 条件；成立）；放弃 Meghan Markle（She does not hold a degree in law and history nor an LLM, which violates condition c3.；依据 条件；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、重复核实

## #8
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：spouse born royal family degree law history LLM business firm name
  - 拿到 E1@8 [45947] Cherie Blair 于 1980 年 3 月 29 日与 Tony Blair 结婚，未在 2011–2020 年间结婚。（关于 Cherie Blair；c2−；直接）
- 候选线：British royal family（相连：Prince Harry[A]、Meghan Markle[A]、British royal family[c1 c2 c3 c4 c5 A]）；放弃 Meghan Markle（She does not have a law and history degree with an LLM as required by the clues；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、改正

## #9
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：individual cyber fraud 2015 2020 married 2018 spouse law history degree LLM firm
- 候选线：House of Windsor（相连：British royal family[A]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

