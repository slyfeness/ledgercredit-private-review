# 1190__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 A（限定：Academy Award Best Picture）
- 查询：Academy Award Best Picture winners directors birthplace Ontario England California Tennessee Munich
  - 拿到 E1@1 [61471] 《Wings》在 1927/28 年获得了奥斯卡最佳影片奖，说明该电影及其制作团队获奖。（关于 《Wings》；c1+；直接）
- 候选线：—；放弃 general information about Academy Awards（doesn't specifically address the director birthplace criteria required by the question；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：自加限定、放过线索

## #2
- 追：未知｜A（限定：Best Picture；2020 2021 2022 2023 2024）
- 查询：Best Picture winner director born Ontario 2020 2021 2022 2023 2024
  - 拿到 E1@2 [45531] 《Oppenheimer》及其导演克里斯托弗·诺兰在2024年获得最佳导演奖，满足“电影及其成员获奖”这一条件。（关于 《Oppenheimer》；c1+；直接） ✓
  - 拿到 E2@2 [45531] 《Everything Everywhere All at Once》及其导演丹尼尔·关和丹尼尔·谢纳特在2023年获得多个奖项，其中包括最佳导演奖，满足“电影及其成员获奖”这一条件。（关于 《Everything Everywhere All at Once》；c1+；直接）
  - 拿到 E3@2 [45531] 《Power of the Dog》及其导演简·坎平在2022年获得最佳导演奖，满足“电影及其成员获奖”这一条件。（关于 《Power of the Dog》；c1+；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1]、Christopher Nolan[c3]、Ontario[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展、自加限定

## #3
- 追：未知｜c1 c3 A（限定：Best Picture；2024）
- 查询：Best Picture winner director birthplace Ontario Canada 2024 Oppenheimer Oppenheimer director Christopher Nolan birthplace
  - 拿到 E1@3 [93623] Christopher Nolan 出生于英格兰的伦敦。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E2@3 [45390] 克里斯托弗·诺兰出生于英格兰伦敦，符合其他四位导演中出生于英格兰的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E3@3 [94796] Christopher Nolan 出生于英格兰伦敦，满足其他四位导演中出生于英格兰的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E4@3 [88074] 克里斯托弗·诺兰出生于英格兰的伦敦，满足其他四位导演中“出生于英格兰”的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E5@3 [51451] 《奥本海默》获奥斯卡最佳影片（以及最佳导演）奖。（关于 《奥本海默》；c1+；直接）
  - 拿到 E6@3 [51451] 克里斯托弗·诺兰出生于英格兰伦敦。（关于 克里斯托弗·诺兰；c4+；直接）
- 候选线：—；放弃 Christopher Nolan（Born in England, not Ontario；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定、放过线索

## #4
- 追：award‑winning movie and its winning year｜A
- 查询：Best Picture winner 2024 director birthplace Ontario Canadian director Oscar
  - 拿到 E1@4 [50233] 《Women Talking》及其导演 Sarah Polley 获得了奥斯卡最佳改编剧本奖。（关于 《Women Talking》；c1+；直接）
  - 拿到 E2@4 [17580] Domee Shi 在 2018 年凭借短片《Bao》获奖。（关于 《Bao》；c1+；直接）
  - 拿到 E3@4 [32825] 《The Decline of the American Empire》在 1987 年的加拿大电影奖（Genie Awards）中获最佳影片奖。（关于 《The Decline of the American Empire》；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：—

## #5
- 追：未知｜c1 c3 A
- 查询：Best Picture winner 2024 2023 2022 director born Ontario birthplace
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #6
- 追：未知｜A
- 查询：Best Picture 2024 winner Oppenheimer nominated films directors birthplace England California Tennessee Munich
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #7
- 追：未知｜c1 c2 c3 c4 A（限定：2024；Best Picture）
- 查询：Best Picture 2024 winner nominated films directors birthplace England California Tennessee Munich
  - 拿到 E1@7 [73200] 《Green Book》获得了奥斯卡最佳影片奖（2018）。（关于 《Green Book》；c1+；直接）
  - 拿到 E2@7 [73200] 《Green Book》在 2018 年获得奥斯卡最佳影片奖。（关于 《Green Book》；A+；直接）
  - 拿到 E3@7 [73200] 《The Descendants》在 2011 年获得奥斯卡提名。（关于 《The Descendants》；c2+；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1 c3]、Emilia Perez[c1]、The Brutalist[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转、自加限定、放过线索

## #8
- 追：award‑winning movie and its winning year｜A（限定：2024；Best Picture）
- 查询：Oppenheimer 2024 Best Picture winner nominees Emilia Perez The Brutalist directors birthplace
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1]、Christopher Nolan[c3]、Emilia Perez[c1]、The Brutalist[c2]）；放弃 Emilia Pérez（Not relevant to the required director birthplaces or award category；依据 条件；成立）；放弃 Jacques Audiard（Not relevant to the required director birthplaces or award category；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、自加限定、改正

## #9
- 追：未知｜A（限定：2024 Oscar Best Picture；Jacques Audiard）
- 查询：Emilia Pérez director Jacques Audiard birthplace France 2024 Oscar Best Picture
- 候选线：The Brutalist（相连：Brady Corbet[c3]、Scottsdale, Arizona[c3]、2024 Oscar[c1]）；放弃 Oppenheimer（Director Christopher Nolan was born in England, not Ontario, so it doesn't satisfy the birthplace requirement.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定

## #10
- 追：award‑winning movie and its winning year｜A
- 查询：The Brutalist director Brady Corbet birthplace Scottsdale Arizona 2024 Oscar
- 候选线：Anora（相连：Sean Baker[c3]）；放弃 Brady Corbet（His birthplace is Arizona, not the required California；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #11
- 追：未知｜A
- 查询：2024 Oscar Best Picture winner Anora director Sean Baker birthplace
  - 拿到 E1@11 [83623] 《Anora》导演 Sean Baker 成为首位在同一夜为同一部电影赢得四项奥斯卡的人员，说明该电影及其制作团队获奖。（关于 《Anora》；c1+；直接） ✓
  - 拿到 E2@11 [83623] Sean Baker 为《Anora》赢得最佳影片、导演、原创剧本和剪辑四项奖项，进一步确认该电影及其团队获奖。（关于 《Anora》；c1+；直接） ✓
  - 拿到 E3@11 [99242] 《Anora》在奥斯卡最佳影片类别获奖，制片人 Samantha Quan 获奖。（关于 《Anora》及其制片人 Samantha Quan；c1+；直接）
  - 拿到 E4@11 [99242] 《Conclave》《Wicked》等九部影片与《Anora》同在该类别竞争，属于被提名的电影。（关于 《Conclave》和《Wicked》等其他电影；c2+；直接）
  - 拿到 E5@11 [91759] 《Anora》获奖，包括最佳影片奖，说明该电影及其制作团队在该奖项类别中获胜。（关于 《Anora》；c1+；直接） ✓
  - 拿到 E6@11 [91759] 导演 Sean Baker 因《Anora》获得最佳导演奖，说明其作为该电影的创作人员在该奖项类别中获胜。（关于 Sean Baker；c1+；直接） ✓
- 候选线：Anora（相连：Sean Baker[c3]、Anora[c1 A]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展

## #12
- 追：director of the award‑winning movie｜c3（限定：Canada）
- 查询：Sean Baker director birthplace born Ontario Canada
- 候选线：—；放弃 Sean Baker（His birthplace is Florida (Miami), not Ontario, so he does not satisfy the director‑born‑in‑Ontario condition.；依据 条件；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：自加限定

## #13
- 追：Sean Baker｜c3（限定：Florida Miami）
- 查询：Sean Baker director born Florida Miami birthplace
- 候选线：Anora（相连：Anora[c1]、Sean Baker[c3]）；放弃 Sean Baker（His birthplace is listed as Florida, which does not match the required Ontario birthplace for the winning movie's director.；依据 条件；不成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：自加限定

## #14
- 追：Sean Baker｜c3（限定：Florida 1968）
- 查询：Sean Baker director birthplace Florida born 1968
- 候选线：Anora（相连：Sean Baker[c3]、Anora[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转、自加限定

## #15
- 追：Sean Baker｜c4（限定：Wikipedia）
- 查询：Sean Baker director Wikipedia birthplace born
  - 拿到 E1@15 [14506] Director X 出生于安大略省的多伦多。（关于 Director X；c3+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定

## #16
- 追：Sean Baker（导演）｜c4（限定：1968 Florida Miami）
- 查询：Sean Baker director born 1968 Florida Miami
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #17
- 追：award‑winning movie and its winning year｜c1 c2 c3 c4 A
- 查询：Sean Baker director Wikipedia
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #18
- 追：Sean Baker｜c4（限定：1968 Florida）
- 查询：Sean Baker director born 1968 Florida
- 候选线：The Florida Project（相连：Sean Baker[c3]、The Florida Project[c1 A]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #19
- 追：Sean Baker｜c4（限定：1968 Miami Florida）
- 查询：Sean Baker director born 1968 Miami Florida
- 候选线：The Florida Project（相连：Sean Baker[c3]、The Florida Project[c1 A]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

