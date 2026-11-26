# 1190__rep1 · b

## #1
- 追：未知｜c1 c3 c4
- 查询：Academy Award Best Picture winners directors birthplace Ontario England California Tennessee Munich
  - 拿到 E1@1 [61471] 《Wings》获得了最佳影片奖（关于 《Wings》；c1+；直接）
  - 拿到 E2@1 [61471] 《The Broadway Melody》获得了最佳影片奖（关于 《The Broadway Melody》；c1+；直接）
  - 拿到 E3@1 [61471] 《All Quiet on the Western Front》获得了最佳影片奖（关于 《All Quiet on the Western Front》；c1+；直接）
- 候选线：—；放弃 general information about Academy Awards（doesn't specifically address the director birthplace criteria required by the question；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：放过线索

## #2
- 追：Best Picture winner｜c1 c3
- 查询：Best Picture winner director born Ontario 2020 2021 2022 2023 2024
  - 拿到 E1@2 [45531] 2024 年，克里斯托弗·诺兰凭《Oppenheimer》获得奥斯卡最佳导演奖，说明该电影及其导演在该类别获奖。（关于 《Oppenheimer》；c1+；直接） ✓
  - 拿到 E2@2 [45531] 2021 年，赵婷凭《Nomadland》获得奥斯卡最佳导演奖，说明该电影及其导演在该类别获奖。（关于 《Nomadland》；c1+；直接）
  - 拿到 E3@2 [45531] 2020 年，奉俊昊凭《Parasite》获得奥斯卡最佳导演奖，说明该电影及其导演在该类别获奖。（关于 《Parasite》；c1+；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1]、Christopher Nolan[c3]、Ontario[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展

## #3
- 追：Oppenheimer｜c1（限定：2024）；Christopher Nolan｜c3（限定：2024）；Ontario Canada｜c3（限定：2024）
- 查询：Best Picture winner director birthplace Ontario Canada 2024 Oppenheimer Oppenheimer director Christopher Nolan birthplace
  - 拿到 E1@3 [93623] Christopher Nolan 出生于英格兰伦敦，满足其他四位导演中出生于英格兰的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E2@3 [45390] Christopher Nolan 出生于英格兰的伦敦。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E3@3 [94796] Christopher Nolan 出生于英格兰的伦敦，满足其他四位导演中有一位出生在英格兰的条件。（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E4@3 [88074] Christopher Nolan was born in London, England.（关于 Christopher Nolan；c4+；直接） ✓
  - 拿到 E5@3 [51451] 《Oppenheimer》获得了最佳影片奖。（关于 《Oppenheimer》；c1+；直接） ✓
  - 拿到 E6@3 [51451] 克里斯托弗·诺兰出生于英国伦敦。（关于 克里斯托弗·诺兰；c3−；直接）
- 候选线：—；放弃 Christopher Nolan（Born in England, not Ontario；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：有进展、自加限定、重复核实

## #4
- 追：未知｜c1 c3（限定：Best Picture）
- 查询：Best Picture winner 2024 director birthplace Ontario Canadian director Oscar
  - 拿到 E1@4 [50233] 《Women Talking》获得了奥斯卡最佳改编剧本奖。（关于 《Women Talking》；c1+；直接）
  - 拿到 E2@4 [50233] Sarah Polley 来自安大略省的多伦多。（关于 Sarah Polley；c3+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #5
- 追：未知｜c1 c3（限定：2024 2023 2022）
- 查询：Best Picture winner 2024 2023 2022 director born Ontario birthplace
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #6
- 追：Oppenheimer｜c1 c2 c4（限定：2024）
- 查询：Best Picture 2024 winner Oppenheimer nominated films directors birthplace England California Tennessee Munich
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定、重复核实

## #7
- 追：Best Picture｜c1 c2 c4
- 查询：Best Picture 2024 winner nominated films directors birthplace England California Tennessee Munich
  - 拿到 E1@7 [73200] 《Green Book》在 2018 年获得奥斯卡最佳影片奖。（关于 《Green Book》；c1+；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1 c3]、Emilia Perez[c1]、The Brutalist[c2]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转

## #8
- 追：Oppenheimer｜c1 c2（限定：2024）；Emilia Perez｜（没问）（限定：2024）；The Brutalist｜（没问）（限定：2024）
- 查询：Oppenheimer 2024 Best Picture winner nominees Emilia Perez The Brutalist directors birthplace
  - 拿到 E1@8 [72926] 《The Brutalist》在金球奖中获最佳剧情、最佳男演员（Adrien Brody）和最佳导演（Brady Corbet）等奖项。（关于 《The Brutalist》；c1+；直接） ✓
  - 拿到 E2@8 [36386] Brady Corbet 出生于亚利桑那州斯科茨代尔，不在安大略省。（关于 Brady Corbet；c3−；直接）
- 候选线：《Oppenheimer》（相连：《Oppenheimer》[c1]、Christopher Nolan[c3]、Emilia Perez[c1]、The Brutalist[c2]）；放弃 Emilia Pérez（Not relevant to the required director birthplaces or award category；依据 条件；成立）；放弃 Jacques Audiard（Not relevant to the required director birthplaces or award category；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：有进展、自加限定、重复核实、查没问的、改正

## #9
- 追：Emilia Pérez｜（没问）；Jacques Audiard｜（没问）；Oscar｜（没问）；France｜（没问）
- 查询：Emilia Pérez director Jacques Audiard birthplace France 2024 Oscar Best Picture
  - 现在接住：E2@8
- 候选线：The Brutalist（相连：Brady Corbet[c3]、Scottsdale, Arizona[c3]、2024 Oscar[c1]）；放弃 Oppenheimer（Director Christopher Nolan was born in England, not Ontario, so it doesn't satisfy the birthplace requirement.；依据 条件；成立）
- 条件：c1 ✔ c2 ○ c3 ✘ c4 ○ A ✔
- 判定：有进展、查没问的、追已排除、改正

## #10
- 追：The Brutalist｜（没问）；Brady Corbet｜（没问）
- 查询：The Brutalist director Brady Corbet birthplace Scottsdale Arizona 2024 Oscar
- 候选线：Anora（相连：Sean Baker[c3]）；放弃 Brady Corbet（His birthplace is Arizona, not the required California；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、查没问的

## #11
- 追：Anora｜c1；Sean Baker｜c3
- 查询：2024 Oscar Best Picture winner Anora director Sean Baker birthplace
  - 拿到 E1@11 [83623] 《Anora》及其导演 Sean Baker 在奥斯卡获奖，赢得多个奖项。（关于 Anora；c1+；直接） ✓
  - 拿到 E2@11 [99242] 《Anora》及其制作人萨曼莎·全（Samantha Quan）获得了最佳影片奖。（关于 《Anora》；c1+；直接） ✓
  - 拿到 E3@11 [91759] 《Oscars 2025 winners list — the night's biggest upsets and surprises》中的句子“‘Anora’ scooped five Oscars including Best Picture, Best Director and Best Actress”表明该电影及其导演获奖。（关于 Anora（电影）；c1+；直接） ✓
  - 拿到 E4@11 [91759] 《Oscars 2025 winners list — the night's biggest upsets and surprises》中的句子“Best Director: Sean Baker, ‘Anora’”表明该导演在该类别获奖。（关于 Sean Baker（导演）；c1+；直接） ✓
- 候选线：Anora（相连：Sean Baker[c3]、Anora[c1 A]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：有进展

## #12
- 追：Sean Baker｜c3
- 查询：Sean Baker director birthplace born Ontario Canada
- 候选线：—；放弃 Sean Baker（His birthplace is Florida (Miami), not Ontario, so he does not satisfy the director‑born‑in‑Ontario condition.；依据 条件；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #13
- 追：Sean Baker｜c3 c4（限定：Florida Miami）
- 查询：Sean Baker director born Florida Miami birthplace
- 候选线：Anora（相连：Anora[c1]、Sean Baker[c3]）；放弃 Sean Baker（His birthplace is listed as Florida, which does not match the required Ontario birthplace for the winning movie's director.；依据 条件；不成立）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转、自加限定

## #14
- 追：Sean Baker｜c3 c4（限定：Florida born 1968）
- 查询：Sean Baker director birthplace Florida born 1968
- 候选线：Anora（相连：Sean Baker[c3]、Anora[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ✔
- 判定：原地打转、自加限定

## #15
- 追：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia birthplace born
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #16
- 追：Sean Baker｜c3 c4（限定：born 1968 Florida Miami）
- 查询：Sean Baker director born 1968 Florida Miami
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转、自加限定

## #17
- 追：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #18
- 追：Sean Baker｜c3
- 查询：Sean Baker director born 1968 Florida
- 候选线：The Florida Project（相连：Sean Baker[c3]、The Florida Project[c1 A]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ○
- 判定：原地打转

## #19
- 追：Sean Baker｜（没问）
- 查询：Sean Baker director born 1968 Miami Florida
- 候选线：The Florida Project（相连：Sean Baker[c3]、The Florida Project[c1 A]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ A ○
- 判定：查没问的

