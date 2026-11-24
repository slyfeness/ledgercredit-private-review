# 1190__rep1 · a

## #1
- 想查：未知｜c3（限定：Academy Award Best Picture）
- 查询：Academy Award Best Picture winners directors birthplace Ontario England California Tennessee Munich
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：未知｜c3 A（限定：Best Picture, 2020–2024 年）
- 查询：Best Picture winner director born Ontario 2020 2021 2022 2023 2024
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：未知｜c3 A（限定：Best Picture, Canada, 2024, Oppenheimer, Christopher Nolan）；计划不符
- 查询：Best Picture winner director birthplace Ontario Canada 2024 Oppenheimer Oppenheimer director Christopher Nolan birthplace
- 返回：新 5 旧 0
  - E1@3 [93623] 克里斯托弗·诺兰出生于英格兰伦敦。（关于 克里斯托弗·诺兰；c3−；直接）
  - E2@3 [51451] 《奥本海默》获得了奥斯卡最佳影片奖。（关于 《奥本海默》；A+；直接）
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、计划不符。档位 跑偏

## #4
- 想查：未知｜c3 A（限定：限定 Best Picture, 2024, 加拿大, 奥斯卡）
- 查询：Best Picture winner 2024 director birthplace Ontario Canadian director Oscar
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：未知｜c3 A（限定：Best Picture, 2024-2022）
- 查询：Best Picture winner 2024 2023 2022 director born Ontario birthplace
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c3 c4 A（限定：2024, Best Picture, Oppenheimer）
- 查询：Best Picture 2024 winner Oppenheimer nominated films directors birthplace England California Tennessee Munich
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c3 A（限定：2024, Best Picture）；未知｜c4 c2（限定：2024, Best Picture）
- 查询：Best Picture 2024 winner nominated films directors birthplace England California Tennessee Munich
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c1 c3 A（限定：2024, Best Picture）；未知｜c2 c4；未知｜c4
- 查询：Oppenheimer 2024 Best Picture winner nominees Emilia Perez The Brutalist directors birthplace
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定、原地打转。档位 跑偏

## #9
- 想查：未知｜c4（限定：France,2024,Oscar,Best Picture）
- 查询：Emilia Pérez director Jacques Audiard birthplace France 2024 Oscar Best Picture
- 返回：新 4 旧 1
  - E1@9 [9925] 雅克·奥迪亚德是法国导演。（关于 Jacques Audiard；c4−；直接）
  - E2@9 [24459] 《Emilia Pérez》在2024年奥斯卡获得13项提名，成为最佳影片竞争者。（关于 Emilia Pérez；无条件；直接）
- 处理：E1@9 没理会；E2@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #10
- 想查：Brady Corbet｜c4（限定：2024, Oscar, Scottsdale, Arizona）
- 查询：The Brutalist director Brady Corbet birthplace Scottsdale Arizona 2024 Oscar
- 返回：新 4 旧 1
- 处理：排除 Brady Corbet（出生地不是加州；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #11
- 想查：Sean Baker｜c3（限定：2024 Oscar Best Picture winner Anora）
- 查询：2024 Oscar Best Picture winner Anora director Sean Baker birthplace
- 返回：新 4 旧 1
  - E1@11 [83623 / 99242 / 91759] Sean Baker 是电影《Anora》的导演。（关于 Sean Baker；c1+；直接）
  - E2@11 [91759] 《Anora》获得了奥斯卡最佳影片奖。（关于 《Anora》；c1+；直接）
- 处理：E1@11 采纳；E2@11 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #12
- 想查：Sean Baker｜c3
- 查询：Sean Baker director birthplace born Ontario Canada
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：Sean Baker｜c3（限定：Florida, Miami）；计划不符
- 查询：Sean Baker director born Florida Miami birthplace
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、计划不符。档位 跑偏

## #14
- 想查：Sean Baker｜c3（限定：Florida, 1968）
- 查询：Sean Baker director birthplace Florida born 1968
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #15
- 想查：Sean Baker｜c3（限定：Wikipedia）
- 查询：Sean Baker director Wikipedia birthplace born
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #16
- 想查：Sean Baker｜c3（限定：1968, Florida, Miami）
- 查询：Sean Baker director born 1968 Florida Miami
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #17
- 想查：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：Sean Baker｜c3（限定：1968, Florida）
- 查询：Sean Baker director born 1968 Florida
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #19
- 想查：Sean Baker｜c3（限定：1968, Miami, Florida）
- 查询：Sean Baker director born 1968 Miami Florida
- 返回：新 0 旧 0
- 处理：无
- 答案链：—（相连：Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

