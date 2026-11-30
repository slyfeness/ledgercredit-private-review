# 429__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5
- 查询：society founded 1960s published article 2020s | college royal charter 1820s lecturer book published 2020s
  - 拿到 E1@1 [60399] Psychonomic Society 成立于 1960 年（1960 年代）。（关于 Psychonomic Society；c1+；直接） ✓
  - 拿到 E2@1 [86676] British Society for Eighteenth-Century Studies 成立于 1971 年，不符合题目中‘1960 年代成立’的条件。（关于 British Society for Eighteenth-Century Studies；c1−；直接） ✓
  - 拿到 E3@1 [57359] Animal Behavior Society 于 1964 年正式成立，满足“该学会在 1960 年代成立”。（关于 Animal Behavior Society；c1+；直接） ✓
  - 拿到 E4@1 [98688] Queen's College at Kingston 获得皇家宪章的年份是 1841 年，不在 1820 年代。（关于 Queen's College at Kingston；c4−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展

## #2
- 追：Psychonomic Society｜c2；未知｜c4
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 author lecturer college | college royal charter 1820s United Kingdom
  - 拿到 E1@2 [79286] Charles I. Abramson 是 22 本书的作者/编辑，说明他写过书并已出版。（关于 Charles I. Abramson；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c4；Psychonomic Bulletin Review｜c2
- 查询：college royal charter 1826 1827 1828 1829 1830 | Psychonomic Bulletin Review article 2020 2021 2022 2023 2024 2025
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #4
- 追：University College London｜c3 c5；未知｜c6
- 查询：University College London lecturer 2020 2021 2022 2023 2024 2025 book published | publishing company founded 1980s psychology
  - 拿到 E1@4 [68567] Jessica Kingsley Publishers 成立于 1987 年，满足出版公司在 1980 年代成立的条件。（关于 Jessica Kingsley Publishers；c6+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展

## #5
- 追：未知｜c3 c5；Jessica Kingsley Publishers｜c5
- 查询：UCL lecturer appointed 2020 2021 2022 2023 2024 book published | Jessica Kingsley Publishers book psychology author
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #6
- 追：Psychonomic Society｜c2 c3（限定：2020 2021 2022 2023 2024 2025）；UCL｜c3（限定：2020 2021 2022 2023 2024 2025）
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 lecturer | UCL psychology lecturer appointed 2020 2021 2022 2023 2024
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定

## #7
- 追：Psychonomic Bulletin Review｜（没问）（限定：2024 2025）；UCL｜c3（限定：2024 2025）
- 查询：Psychonomic Bulletin Review article 2024 2025 author | UCL appointed lecturer 2024 2025 psychology
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：查没问的、自加限定、原地打转

## #8
- 追：Jessica Kingsley Publishers｜c5（限定：2020 2021 2022 2023 2024；2024 psychology）；UCL｜c3 c5（限定：2020 2021 2022 2023 2024；2024 psychology）
- 查询：Jessica Kingsley Publishers book 2020 2021 2022 2023 2024 author | UCL appointed lecturer 2024 psychology book published
  - 拿到 E1@8 [81937] Laurie Lico Albanese 是《Stolen Beauty》的作者，该书已出版。（关于 Laurie Lico Albanese；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定

## #9
- 追：Psychonomic Bulletin Review｜c7（限定：2024 2025）；UCL｜c3 c5（限定：2024 2025）
- 查询：Psychonomic Bulletin Review article 2024 2025 references studies authors | UCL appointed lecturer 2024 2025 author book
  - 拿到 E1@9 [70522] Edmund de Waal 在 2010 年出版了他的家族回忆录《The Hare with Amber Eyes: A Hidden Inheritance》，因此他写的书已出版。（关于 Edmund de Waal；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：自加限定、原地打转

## #10
- 追：Psychonomic Society｜c2 c3；Jessica Kingsley｜c5 c3
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 author lecturer UCL | book published Jessica Kingsley 2024 author UCL lecturer
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

