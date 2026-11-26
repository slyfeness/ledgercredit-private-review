# 301__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：cyber fraud 2015 2020 royal family spouse law history LLM degree
  - 拿到 E1@1 [56267] 文中指出查尔斯王子于 2005 年 4 月 9 日结婚，未在 2011–2020 年间结婚。（关于 Prince Charles；c2−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #2
- 追：Pawan Kumar Bansal｜c1 A
- 查询：Pawan Kumar Bansal cyber fraud royal family spouse
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #3
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：2023 article cyber fraud individual spouse law history LLM college firm
  - 拿到 E1@3 [54191] 他们于2023年10月结婚，不在2011至2020年之间。（关于 Alexander；c2−；直接）
  - 拿到 E2@3 [89069] Julie Harkness Cooke 获得了剑桥大学的法学硕士（LLM）奖学金。（关于 Julie Harkness Cooke；c3+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：未知｜A
- 查询：royal family spouse born 2011 2020 marriage law degree history LLM
  - 拿到 E1@4 [34207] 文档标题及内容中明确指出‘House of Windsor’是皇室家族的名称。（关于 House of Windsor；A+；直接）
- 候选线：British royal family（相连：the individual (businessperson involved in cyber fraud)[c1 c5]、the spouse (law and history graduate with LLM, firm owner)[c2 c3 c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：British royal family｜c1 c2 c3 c4 c5 A
- 查询：individual cyber fraud 2015 2020 businessperson spouse law history LLM firm
- 候选线：British royal family（相连：Prince Harry[c1 c2 c3 c4 c5]、the individual (businessperson involved in cyber fraud)[c1 c5]、the spouse (law and history graduate with LLM, firm owner)[c2 c3 c4]）；放弃 other royals（did not seem to match the detailed cyber‑fraud, marriage and spouse background criteria；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #6
- 追：Prince Harry｜c1 c2 c5 A
- 查询：Prince Harry business cyber fraud 2015 2020 Meghan Markle
  - 拿到 E1@6 [72263] 哈里王子于2018年5月在温莎城堡与梅根·马克尔结婚，符合2011至2020年间结婚的条件。（关于 Prince Harry；c2+；直接） ✓
  - 拿到 E2@6 [72263] 2021年6月6日，哈里王子与梅根的第二个孩子莉莉贝特出生，符合2015至2021年间有子女的条件。（关于 Prince Harry；c5+；直接） ✓
- 候选线：British royal family（相连：Prince Harry[c1 c2 c5]、the individual (businessperson involved in cyber fraud)[c1 c5]、the spouse (law and history graduate with LLM, firm owner)[c2 c3 c4]）；放弃 another European royal family（does not specifically match the detailed criteria；依据 条件；看不出）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ A ○
- 判定：有进展

## #7
- 追：British royal family｜c1 c2 c3 c4 c5 A
- 查询：Prince Harry business venture fraud 2015 2020 Meghan Markle degree law history
- 候选线：—；放弃 Prince Harry（His spouse Meghan Markle does not have a law and history degree with an LLM, so the royal‑spouse criteria are not met.；依据 条件；不成立）；放弃 Meghan Markle（She lacks the required law and history degree and LLM, making her unsuitable as the spouse described.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #8
- 追：British royal family｜c1 c2 c3 c4 c5 A
- 查询：spouse born royal family degree law history LLM business firm name
  - 现在接住：E1@4
- 候选线：House of Windsor（相连：Prince Harry[]）；放弃 Meghan Markle（does not have a law and history degree with an LLM as required；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ A ✔
- 判定：有进展、改正

## #9
- 追：the individual (businessperson involved in cyber fraud)｜c1 c2 c3 c4 c5 A
- 查询：individual cyber fraud 2015 2020 married 2018 spouse law history degree LLM firm
- 候选线：House of Windsor（相连：House of Windsor[A]、Prince Harry[]）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ A ✔
- 判定：—

