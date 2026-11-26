# 301__rep1 · b

## #1
- 追：未知｜c1 c3
- 查询：cyber fraud 2015 2020 royal family spouse law history LLM degree
  - 拿到 E1@1 [56267] 《Wedding of Prince Charles and Camilla Parker Bowles - Wikipedia》记载，查尔斯王子与卡米拉·帕克·鲍尔斯的婚礼于 2005 年 4 月 9 日举行。（关于 Prince Charles；c2−；直接）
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
  - 拿到 E1@3 [54191] Alexander 于 2023 年 10 月与 Valerie Beckman 结婚，不在 2011–2020 年间。（关于 Alexander；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c2 c3
- 查询：royal family spouse born 2011 2020 marriage law degree history LLM
- 候选线：British royal family（相连：the individual (businessperson involved in cyber fraud)[c1 c5]、the spouse (law and history graduate with LLM, firm owner)[c2 c3 c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #5
- 追：未知｜c1 c3 c4 c5
- 查询：individual cyber fraud 2015 2020 businessperson spouse law history LLM firm
- 候选线：British royal family（相连：Prince Harry[c1 c2 c3 c4 c5]、the individual (businessperson involved in cyber fraud)[c1 c5]、the spouse (law and history graduate with LLM, firm owner)[c2 c3 c4]）；放弃 other royals（did not seem to match the detailed cyber‑fraud, marriage and spouse background criteria；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #6
- 追：Prince Harry｜c1 c5
- 查询：Prince Harry business cyber fraud 2015 2020 Meghan Markle
  - 拿到 E1@6 [24878] Prince Harry 与 Meghan Markle 已婚，符合 2011–2020 年间结婚的条件。（关于 Prince Harry；c2+；推断） ✓
  - 拿到 E2@6 [24878] Prince Harry 与 Meghan Markle 有子女，符合 2015–2021 年间有子女的条件。（关于 Prince Harry；c5+；推断） ✓
  - 拿到 E3@6 [72263] 哈里王子于2018年5月在温莎城堡与梅根·马克尔结婚，符合在2011至2020年间结婚的条件。（关于 Prince Harry；c2+；直接） ✓
- 候选线：British royal family（相连：Prince Harry[c1 c2 c5]、the individual (businessperson involved in cyber fraud)[c1 c5]、the spouse (law and history graduate with LLM, firm owner)[c2 c3 c4]）；放弃 another European royal family（does not specifically match the detailed criteria；依据 条件；看不出）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ A ○
- 判定：有进展

## #7
- 追：Prince Harry｜c1；Meghan Markle｜c3
- 查询：Prince Harry business venture fraud 2015 2020 Meghan Markle degree law history
- 候选线：—；放弃 Prince Harry（His spouse Meghan Markle does not have a law and history degree with an LLM, so the royal‑spouse criteria are not met.；依据 条件；不成立）；放弃 Meghan Markle（She lacks the required law and history degree and LLM, making her unsuitable as the spouse described.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #8
- 追：未知｜c3 c4
- 查询：spouse born royal family degree law history LLM business firm name
- 候选线：House of Windsor（相连：Prince Harry[]）；放弃 Meghan Markle（does not have a law and history degree with an LLM as required；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ A ○
- 判定：原地打转

## #9
- 追：未知｜c1 c2 c3 c4
- 查询：individual cyber fraud 2015 2020 married 2018 spouse law history degree LLM firm
- 候选线：House of Windsor（相连：House of Windsor[A]、Prince Harry[]）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ A ○
- 判定：原地打转

