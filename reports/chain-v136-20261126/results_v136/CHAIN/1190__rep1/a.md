# 1190__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 A（限定：Academy Award Best Picture）
- 查询：Academy Award Best Picture winners directors birthplace Ontario England California Tennessee Munich
- 候选线：—；放弃 Academy Awards（Only general information was found, which does not pinpoint the specific movie and director birthplace required.；依据 无依据；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：自加限定

## #2
- 追：未知｜c3 c4 A（限定：2020 2021 2022 2023 2024）
- 查询：Best Picture winner director born Ontario 2020 2021 2022 2023 2024
  - 拿到 E1@2 [45531] 2024 年，克里斯托弗·诺兰凭借《奥本海默》获得最佳导演奖。（关于 《Every Best Director Oscar Winner, Ever》的作者；c1+；直接） ✓
  - 拿到 E2@2 [45531] 2023 年，丹尼尔·关和丹尼尔·谢纳特执导的《瞬息全宇宙》获得最佳导演奖。（关于 《Every Best Director Oscar Winner, Ever》的作者；c1+；直接） ✓
  - 拿到 E3@2 [45531] 2022 年，简·坎平凭借《犬之力》获得最佳导演奖。（关于 《Every Best Director Oscar Winner, Ever》的作者；c1+；直接） ✓
- 候选线：Oppenheimer（相连：Oppenheimer[c1 c3]、Christopher Nolan[c3]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定

## #3
- 追：未知｜c1 c2 c3 c4 A（限定：Best Picture；2024）
- 查询：Best Picture winner director birthplace Ontario Canada 2024 Oppenheimer Oppenheimer director Christopher Nolan birthplace
  - 拿到 E1@3 [93623] 克里斯托弗·诺兰出生于英格兰的伦敦，满足其他四位导演中出生于英格兰的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E2@3 [45390] 克里斯托弗·诺兰出生于英格兰的伦敦。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E3@3 [94796] Christopher Nolan 出生于英格兰伦敦。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E4@3 [88074] 克里斯托弗·诺兰出生于英格兰的伦敦。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E5@3 [51451] 《Oppenheimer》获得了奥斯卡最佳影片奖（以及最佳导演奖），因此该电影及其导演在该奖项的一个类别中获奖。（关于 《Christopher Nolan - Wikipedia》的作者；c1+；直接） ✓
  - 拿到 E6@3 [51451] 克里斯托弗·诺兰的出生地是英国伦敦，满足“其他四位导演中有一位出生于英格兰”。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E7@3 [51451] 克里斯托弗·诺兰出生于英国伦敦，而非安大略省，因此获奖电影的导演并未出生在安大略。（关于 Christopher Nolan；c3−；推断） ✓
- 候选线：—；放弃 Christopher Nolan（He was born in England, not Ontario；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定

## #4
- 追：未知｜A c3 c4（限定：2024；Best Picture；Oscar）
- 查询：Best Picture winner 2024 director birthplace Ontario Canadian director Oscar
  - 拿到 E1@4 [50233] 《Women Talking》的导演萨拉·波莉在奥斯卡获最佳改编剧本奖，说明该电影及其导演在该奖项类别中获奖。（关于 《Women Talking》；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #5
- 追：未知｜c1 c3 A
- 查询：Best Picture winner 2024 2023 2022 director born Ontario birthplace
- 候选线：—；放弃 Oppenheimer（director Christopher Nolan was born in England, not Ontario；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展

## #6
- 追：未知｜c1 c2 c3 c4 A（限定：2024）
- 查询：Best Picture 2024 winner Oppenheimer nominated films directors birthplace England California Tennessee Munich
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #7
- 追：未知｜c3 c4 A
- 查询：Best Picture 2024 winner nominated films directors birthplace England California Tennessee Munich
- 候选线：Oppenheimer（相连：Oppenheimer[c1]、Emilia Perez[c2]、The Brutalist[c2]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、改正

## #8
- 追：未知｜c1 c2 c3 c4 A（限定：2024）
- 查询：Oppenheimer 2024 Best Picture winner nominees Emilia Perez The Brutalist directors birthplace
  - 拿到 E1@8 [72926] 《The Brutalist》在金球奖中获最佳剧情奖（导演 Brady Corbet 获最佳导演奖）。（关于 《The Brutalist》；c1+；直接）
  - 拿到 E2@8 [36386] Brady Corbet 出生于美国亚利桑那州斯科茨代尔，而非安大略省。（关于 Brady Corbet；c3−；直接）
- 候选线：Oppenheimer（相连：Oppenheimer[c1]、Christopher Nolan[c3]、Emilia Perez[c2]、The Brutalist[c2]）；放弃 Emilia Pérez（Birthplace France does not match the Ontario requirement for the winning director；依据 无依据；不成立）；放弃 Jacques Audiard（Birthplace France does not match the Ontario requirement for the winning director；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✘ c4 ✔ A ○
- 判定：原地打转、自加限定、放过线索、漏采证据、改正

## #9
- 追：未知｜A（限定：2024 Oscar Best Picture；Emilia Pérez）
- 查询：Emilia Pérez director Jacques Audiard birthplace France 2024 Oscar Best Picture
  - 拿到 E1@9 [19778] 《Anatomy of a Fall》及其导演兼编剧Justine Triet和合写者Arthur Harari在第96届奥斯卡获最佳原创剧本奖。（关于 《Anatomy of a Fall》；c1+；直接）
  - 现在接住：E1@8、E2@8
- 候选线：The Brutalist（相连：Brady Corbet[c3]、2024 Oscar[A]）；放弃 Oppenheimer（The director Christopher Nolan was born in England, not in Ontario, so it does not satisfy the birthplace condition.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✘ c4 ○ A ✔
- 判定：有进展、自加限定、改正

## #10
- 追：未知｜c3 c4 A
- 查询：The Brutalist director Brady Corbet birthplace Scottsdale Arizona 2024 Oscar
- 候选线：Anora（相连：Sean Baker[c3]、2024 Oscar[c1]）；放弃 Brady Corbet（His birthplace is Arizona, not California as required；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #11
- 追：未知｜A c3
- 查询：2024 Oscar Best Picture winner Anora director Sean Baker birthplace
  - 拿到 E1@11 [83623] Sean Baker 获得奥斯卡奖，意味着电影《Anora》及其导演（剧组成员）在该奖项的某个类别中获奖。（关于 《'Anora' director Sean Baker makes Oscars history with four wins for the same movie》的作者；c1+；直接） ✓
  - 拿到 E2@11 [99242] 《Anora》获得了奥斯卡最佳影片奖。（关于 《Canadian 'Anora' producer Samantha Quan, Vancouver 'Dune' VFX supervisors among Oscar winners》的作者；c1+；直接） ✓
  - 拿到 E3@11 [91759] 《Anora》获最佳影片、最佳导演等多个奖项，说明它在该类别中获奖。（关于 《Anora》；c1+；直接） ✓
- 候选线：Anora（相连：Anora[c1]、Sean Baker[c3]、2024 Oscar[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展

## #12
- 追：Sean Baker｜c3
- 查询：Sean Baker director birthplace born Ontario Canada
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：—

## #13
- 追：未知｜c1 c2 c3 c4 A（限定：Florida Miami）
- 查询：Sean Baker director born Florida Miami birthplace
- 候选线：Anora（相连：Anora[c1]、Sean Baker[c3]）；放弃 Sean Baker（His birthplace is associated with Florida, not Ontario as required.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转、自加限定

## #14
- 追：未知｜c1 c2 c3 c4 A
- 查询：Sean Baker director birthplace Florida born 1968
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #15
- 追：Sean Baker｜c4
- 查询：Sean Baker director Wikipedia birthplace born
  - 拿到 E1@15 [14506] Director X 出生于加拿大安大略省的多伦多，满足导演出生于安大略的条件。（关于 Director X；c3+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展

## #16
- 追：Sean Baker｜c4（限定：1968 Florida Miami）
- 查询：Sean Baker director born 1968 Florida Miami
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #17
- 追：Sean Baker｜c4
- 查询：Sean Baker director Wikipedia
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #18
- 追：未知｜A（限定：Florida 1968）
- 查询：Sean Baker director born 1968 Florida
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #19
- 追：Sean Baker｜c4（限定：1968 Miami Florida）
- 查询：Sean Baker director born 1968 Miami Florida
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

