# 429__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5
- 查询：society founded 1960s published article 2020s | college royal charter 1820s lecturer book published 2020s
  - 拿到 E1@1 [60399] Psychonomic Society 成立于 1960 年，符合题目中‘该学会在 1960 年代成立’的条件。（关于 Psychonomic Society；c1+；直接） ✓
  - 拿到 E2@1 [51796] 该协会在 2003 年时已成立 44 年，推算成立于 1959 年，不符合 1960 年代成立的条件。（关于 Society of Christian Ethics；c1−；推断）
  - 拿到 E3@1 [57359] Animal Behavior Society 于 1964 年正式成立，满足“该学会在 1960 年代成立”的条件。（关于 Animal Behavior Society；c1+；直接） ✓
  - 拿到 E4@1 [98688] 文中指出 Queen's College at Kingston 的皇家宪章于 1841 年颁发，不符合 1820 年代的要求。（关于 Queen's College at Kingston；c4−；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展

## #2
- 追：Psychonomic Society｜c2 c3；college｜c4
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 author lecturer college | college royal charter 1820s United Kingdom
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：重复核实

## #3
- 追：未知｜c4；未知｜c2
- 查询：college royal charter 1826 1827 1828 1829 1830 | Psychonomic Bulletin Review article 2020 2021 2022 2023 2024 2025
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #4
- 追：University College London｜c3 c5（限定：psychology）；未知｜c6（限定：psychology）
- 查询：University College London lecturer 2020 2021 2022 2023 2024 2025 book published | publishing company founded 1980s psychology
  - 拿到 E1@4 [68567] Jessica Kingsley Publishers 成立于 1987 年，满足出版公司在 1980 年代成立的条件。（关于 Jessica Kingsley Publishers；c6+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展、自加限定

## #5
- 追：UCL lecturer｜c3 c5；Jessica Kingsley Publishers｜c5
- 查询：UCL lecturer appointed 2020 2021 2022 2023 2024 book published | Jessica Kingsley Publishers book psychology author
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：—

## #6
- 追：Psychonomic Society｜c2 c3；UCL｜c3
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 lecturer | UCL psychology lecturer appointed 2020 2021 2022 2023 2024
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #7
- 追：Psychonomic Bulletin Review｜（没问）；UCL｜c3
- 查询：Psychonomic Bulletin Review article 2024 2025 author | UCL appointed lecturer 2024 2025 psychology
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：查没问的、原地打转

## #8
- 追：Jessica Kingsley Publishers｜c5；UCL｜c3 c5
- 查询：Jessica Kingsley Publishers book 2020 2021 2022 2023 2024 author | UCL appointed lecturer 2024 psychology book published
  - 拿到 E1@8 [24674] Drew Curtis 撰写的书已出版。（关于 Drew Curtis；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #9
- 追：Psychonomic Bulletin Review｜c7；UCL｜c3 c5
- 查询：Psychonomic Bulletin Review article 2024 2025 references studies authors | UCL appointed lecturer 2024 2025 author book
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #10
- 追：Psychonomic Society｜c1 c2 c3；Jessica Kingsley｜c5 c6
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 author lecturer UCL | book published Jessica Kingsley 2024 author UCL lecturer
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：重复核实、原地打转

