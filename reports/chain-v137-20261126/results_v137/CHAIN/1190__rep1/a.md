# 1190__rep1 · a

## #1
- 追：Academy Award Best Picture｜c1 c2 c3 c4
- 查询：Academy Award Best Picture winners directors birthplace Ontario England California Tennessee Munich
  - 拿到 E1@1 [81795] Lewis Milestone 因执导《Two Arabian Knights》在 1927/1928 年获得奥斯卡最佳导演（喜剧）奖。（关于 Two Arabian Knights（电影）；c1+；直接）
- 候选线：—；放弃 Academy Awards（Only general information was found, which does not pinpoint the specific movie and director birthplace required.；依据 无依据；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：—

## #2
- 追：未知｜c3
- 查询：Best Picture winner director born Ontario 2020 2021 2022 2023 2024
  - 拿到 E1@2 [45531] 《Oppenheimer》在2024年获得了该奖项的最佳导演奖。（关于 《Oppenheimer》；c1+；直接） ✓
  - 拿到 E2@2 [45531] 《Everything Everywhere All at Once》在2023年获得了该奖项的最佳导演奖。（关于 《Everything Everywhere All at Once》；c1+；直接）
  - 拿到 E3@2 [45531] 《Power of the Dog》在2022年获得了该奖项的最佳导演奖。（关于 《Power of the Dog》；c1+；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1 c3]、Christopher Nolan[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展

## #3
- 追：Oppenheimer｜c1 A（限定：2024）；Christopher Nolan｜c3（限定：2024）
- 查询：Best Picture winner director birthplace Ontario Canada 2024 Oppenheimer Oppenheimer director Christopher Nolan birthplace
  - 拿到 E1@3 [93623] Christopher Nolan 出生于英格兰。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E2@3 [45390] Christopher Nolan 出生于英格兰（伦敦），满足其他四位导演中出生于英格兰的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E3@3 [94796] Christopher Nolan 出生于英格兰。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E4@3 [88074] Christopher Nolan 出生于英格兰。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E5@3 [51451] 克里斯托弗·诺兰出生于英格兰伦敦，满足其他四位导演中出生于英格兰的条件。（关于 克里斯托弗·诺兰；c4+；直接）
  - 拿到 E6@3 [51451] 《奥本海默》获得了奥斯卡最佳影片奖，导演克里斯托弗·诺兰也获最佳导演奖，满足电影及其剧组获奖的条件。（关于 《奥本海默》；c1+；直接）
- 候选线：—；放弃 Christopher Nolan（He was born in England, not Ontario；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定、重复核实

## #4
- 追：未知｜c1 c3（限定：Best Picture；2024）
- 查询：Best Picture winner 2024 director birthplace Ontario Canadian director Oscar
  - 拿到 E1@4 [50233] Polley 执导的《Women Talking》获奥斯卡最佳改编剧本奖。（关于 电影《Women Talking》及其剧组；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：自加限定、原地打转、放过线索

## #5
- 追：未知｜c1 c3
- 查询：Best Picture winner 2024 2023 2022 director born Ontario birthplace
- 候选线：—；放弃 Oppenheimer（director Christopher Nolan was born in England, not Ontario；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展

## #6
- 追：Oppenheimer｜c1 c2 c4
- 查询：Best Picture 2024 winner Oppenheimer nominated films directors birthplace England California Tennessee Munich
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、追已排除、重复核实

## #7
- 追：未知｜c1 c2 c4（限定：2024）
- 查询：Best Picture 2024 winner nominated films directors birthplace England California Tennessee Munich
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1]、Emilia Perez[c2]、The Brutalist[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转、自加限定、改正

## #8
- 追：Oppenheimer｜c1（限定：2024）；Emilia Perez｜c1（限定：2024）；The Brutalist｜c2（限定：2024）
- 查询：Oppenheimer 2024 Best Picture winner nominees Emilia Perez The Brutalist directors birthplace
  - 拿到 E1@8 [72926] 《The Brutalist》在金球奖中获最佳剧情、最佳演员（Adrien Brody）和最佳导演（Brady Corbet），即该电影及其导演获奖。（关于 《The Brutalist》；c1+；直接） ✓
  - 拿到 E2@8 [36386] 布雷迪·科尔贝特出生于美国亚利桑那州斯科茨代尔，而非安大略省。（关于 Brady Corbet；c3−；直接）
  - 拿到 E3@8 [36386] 布雷迪·科尔贝特出生于美国亚利桑那州斯科茨代尔，既不在英格兰、加利福尼亚、田纳西，也不在慕尼黑。（关于 Brady Corbet；c4−；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1]、Christopher Nolan[c3]、Emilia Perez[c2]、The Brutalist[c2]）；放弃 Emilia Pérez（Birthplace France does not match the Ontario requirement for the winning director；依据 无依据；不成立）；放弃 Jacques Audiard（Birthplace France does not match the Ontario requirement for the winning director；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：有进展、自加限定、重复核实、改正

## #9
- 追：Emilia Pérez｜（没问）（限定：2024）；Jacques Audiard｜（没问）（限定：2024）；Oscar｜（没问）（限定：2024）；France｜（没问）（限定：2024）
- 查询：Emilia Pérez director Jacques Audiard birthplace France 2024 Oscar Best Picture
  - 拿到 E1@9 [19778] 《Anatomy of a Fall》在奥斯卡获最佳原创剧本奖，说明该电影在某一类别获奖。（关于 Anatomy of a Fall；c1+；直接）
  - 拿到 E2@9 [19778] 导演兼编剧 Justine Triet 因《Anatomy of a Fall》获奥斯卡最佳原创剧本奖，说明其所在的电影及其本人在该类别获奖。（关于 Justine Triet；c1+；直接）
  - 现在接住：E2@8、E3@8
- 候选线：The Brutalist（相连：Brady Corbet[c3]、2024 Oscar[A]）；放弃 Oppenheimer（The director Christopher Nolan was born in England, not in Ontario, so it does not satisfy the birthplace condition.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✘ c4 ✘ A ✔
- 判定：有进展、查没问的、自加限定、追已排除、改正

## #10
- 追：The Brutalist｜A（限定：2024）
- 查询：The Brutalist director Brady Corbet birthplace Scottsdale Arizona 2024 Oscar
- 候选线：Anora（相连：Sean Baker[c3]、2024 Oscar[c1]）；放弃 Brady Corbet（His birthplace is Arizona, not California as required；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：自加限定

## #11
- 追：Anora｜c1（限定：2024）；Sean Baker｜c3（限定：2024）
- 查询：2024 Oscar Best Picture winner Anora director Sean Baker birthplace
  - 拿到 E1@11 [91759] 导演 Sean Baker 的电影《Anora》在该奖项类别中获奖。（关于 Sean Baker；c1+；直接） ✓
- 候选线：Anora（相连：Anora[c1]、Sean Baker[c3]、2024 Oscar[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定

## #12
- 追：Sean Baker｜c3
- 查询：Sean Baker director birthplace born Ontario Canada
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #13
- 追：Sean Baker｜c3 c4（限定：Florida Miami）
- 查询：Sean Baker director born Florida Miami birthplace
- 候选线：Anora（相连：Anora[c1]、Sean Baker[c3]）；放弃 Sean Baker（His birthplace is associated with Florida, not Ontario as required.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #14
- 追：Sean Baker｜（没问）（限定：Florida born 1968）
- 查询：Sean Baker director birthplace Florida born 1968
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：查没问的、自加限定

## #15
- 追：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia birthplace born
  - 拿到 E1@15 [14506] Director X 出生于加拿大安大略省多伦多，满足导演出生于安大略的条件。（关于 Director X；c3+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展

## #16
- 追：Sean Baker｜（没问）（限定：born 1968 Florida Miami）
- 查询：Sean Baker director born 1968 Florida Miami
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、查没问的、自加限定

## #17
- 追：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #18
- 追：Sean Baker｜c3 c4
- 查询：Sean Baker director born 1968 Florida
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #19
- 追：Sean Baker｜（没问）（限定：born 1968 Miami Florida）
- 查询：Sean Baker director born 1968 Miami Florida
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、查没问的、自加限定

