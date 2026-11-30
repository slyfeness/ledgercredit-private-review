# 429__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7
- 查询：society founded 1960s published article 2020s | college royal charter 1820s lecturer book published 2020s
- 返回：新 10 旧 0
  - E1@1 [57359] Animal Behavior Society 于 1964 年正式成立。（关于 Animal Behavior Society；c1+；直接）
  - E2@1 [98688] 该学院的皇家宪章于 1841 年颁发，未在 1820 年代获得。（关于 Queen's College at Kingston；c4−；推断）
- 处理：E1@1 采纳；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 author lecturer college | college royal charter 1820s United Kingdom
- 返回：新 5 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：college with a royal charter in the 1820s (United Kingdom)｜c4；未知｜c2
- 查询：college royal charter 1826 1827 1828 1829 1830 | Psychonomic Bulletin Review article 2020 2021 2022 2023 2024 2025
- 返回：新 5 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c3 c4 c5 c6 A（限定：psychology）
- 查询：University College London lecturer 2020 2021 2022 2023 2024 2025 book published | publishing company founded 1980s psychology
- 返回：新 9 旧 1
  - E1@4 [36739] 《Utrecht University》的作者的第一本书是一部关于漫画和图像小说的论文集，于 2010 年 10 月出版。（关于 《Utrecht University》的作者；c5+；直接）
  - E2@4 [36739] 《Utrecht University》的作者的专著《Capitalist Superheroes: Caped Crusaders in the Neoliberal Age》于 2012 年由 Zero Books 出版。（关于 《Utrecht University》的作者；c5+；直接）
  - E3@4 [36739] 《Utrecht University》的作者的著作《Transmedia: Storytelling in the Digital Age》于 2013 年由 Amsterdam University Press（荷兰）出版。（关于 《Utrecht University》的作者；c5+；直接）
  - E4@4 [68567] Jessica Kingsley Publishers 成立于 1987 年。（关于 Jessica Kingsley Publishers；c6+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E4@4 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #5
- 想查：未知｜c3 c4 c5 c6
- 查询：UCL lecturer appointed 2020 2021 2022 2023 2024 book published | Jessica Kingsley Publishers book psychology author
- 返回：新 6 旧 4
  - E1@5 [76849] Horatio Clare 写了《Heavy Light: A Journey Through Madness, Mania and Healing》（关于 Horatio Clare；c5+；直接）
- 处理：E1@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #6
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 lecturer | UCL psychology lecturer appointed 2020 2021 2022 2023 2024
- 返回：新 5 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c2 c3 c4 c5 A
- 查询：Psychonomic Bulletin Review article 2024 2025 author | UCL appointed lecturer 2024 2025 psychology
- 返回：新 2 旧 8
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #8
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A（限定：psychology）
- 查询：Jessica Kingsley Publishers book 2020 2021 2022 2023 2024 author | UCL appointed lecturer 2024 psychology book published
- 返回：新 5 旧 5
  - E1@8 [24674] Drew Curtis of the Angelo State University psychology faculty has published his fourth book "Big Liars: What Psychological Science Tells Us About Lying and How You Can Avoid Being Duped," through American Psychological Association (APA) Publishing.（关于 Drew Curtis；c5+；直接）
- 处理：E1@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #9
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：Psychonomic Bulletin Review article 2024 2025 references studies authors | UCL appointed lecturer 2024 2025 author book
- 返回：新 3 旧 7
  - E1@9 [70522] Edmund de Waal 在 2010 年出版了他的家族回忆录《The Hare with Amber Eyes》，因此满足作者写书并出版的条件。（关于 Edmund de Waal；c5+；直接）
  - E2@9 [70522] Edmund de Waal 在 2015 年出版了第二本书《The White Road》，同样满足作者写书并出版的条件。（关于 Edmund de Waal；c5+；直接）
- 处理：E1@9 没理会；E2@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #10
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 author lecturer UCL | book published Jessica Kingsley 2024 author UCL lecturer
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

