# 1190__rep1 · b

## #1
- 想查：未知｜c1 c3（限定：限定在 Academy Award Best Picture 类别）；未知｜c2 c4（限定：限定在 Academy Award Best Picture 类别）
- 查询：Academy Award Best Picture winners directors birthplace Ontario England California Tennessee Munich
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：未知｜c3（限定：Best Picture, 2020-2024）
- 查询：Best Picture winner director born Ontario 2020 2021 2022 2023 2024
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：未知｜c1 c3（限定：Best Picture, 2024, Oppenheimer, Christopher Nolan）
- 查询：Best Picture winner director birthplace Ontario Canada 2024 Oppenheimer Oppenheimer director Christopher Nolan birthplace
- 返回：新 5 旧 0
  - E1@3 [93623] 克里斯托弗·诺兰出生于英国伦敦。（关于 克里斯托弗·诺兰；c3−；直接）
  - E2@3 [51451] 《奥本海默》获得了奥斯卡最佳影片奖。（关于 《奥本海默》；c1+；直接）
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1 c3（限定：Best Picture, 2024, Canadian, Oscar）；计划不符
- 查询：Best Picture winner 2024 director birthplace Ontario Canadian director Oscar
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、计划不符。档位 跑偏

## #5
- 想查：未知｜c1 c3（限定：限定 Best Picture, 2022-2024）
- 查询：Best Picture winner 2024 2023 2022 director born Ontario birthplace
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c1 c3（限定：Best Picture, 2024, Oppenheimer）；未知｜c2 c4（限定：Best Picture, 2024, Oppenheimer）
- 查询：Best Picture 2024 winner Oppenheimer nominated films directors birthplace England California Tennessee Munich
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c1 c3（限定：Best Picture, 2024, birthplace）；未知｜c2 c4（限定：Best Picture, 2024, birthplace）
- 查询：Best Picture 2024 winner nominated films directors birthplace England California Tennessee Munich
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：《奥本海默》｜c1 c2 c3 c4（限定：2024, Best Picture）
- 查询：Oppenheimer 2024 Best Picture winner nominees Emilia Perez The Brutalist directors birthplace
- 返回：新 5 旧 0
  - E1@8 [36386] 《The Brutalist》获得了包括最佳影片在内的三项奥斯卡提名。（关于 The Brutalist；c2+；直接）
  - E2@8 [36386] Brady Corbet 出生于美国亚利桑那州斯科茨代尔。（关于 Brady Corbet；c4−；直接）
- 处理：E1@8 没理会；E2@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定。档位 跑偏

## #9
- 想查：未知｜c4（限定：France, 2024, Oscar Best Picture）
- 查询：Emilia Pérez director Jacques Audiard birthplace France 2024 Oscar Best Picture
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #10
- 想查：Brady Corbet｜c4 c2（限定：2024, Oscar, Scottsdale, Arizona）
- 查询：The Brutalist director Brady Corbet birthplace Scottsdale Arizona 2024 Oscar
- 返回：新 4 旧 1
- 处理：E2@8 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展

## #11
- 想查：Anora｜c1 c3（限定：2024, Oscar, Best Picture, Sean Baker）
- 查询：2024 Oscar Best Picture winner Anora director Sean Baker birthplace
- 返回：新 4 旧 1
  - E1@11 [91759] 《Anora》在奥斯卡获最佳影片奖。（关于 Anora；c1+；直接）
  - E2@11 [83623 / 99242] Sean Baker 是《Anora》的导演。（关于 Sean Baker；无条件；直接）
  - E3@11 [91759] 《Anora》在第97届奥斯卡（2025 年）获奖。（关于 Anora；A+；直接）
- 处理：E1@11 采纳；E2@11 采纳；E3@11 采纳
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #12
- 想查：Sean Baker｜c3（限定：Canada）
- 查询：Sean Baker director birthplace born Ontario Canada
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定。档位 跑偏

## #13
- 想查：Sean Baker｜c3（限定：Florida, Miami）；计划不符
- 查询：Sean Baker director born Florida Miami birthplace
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、计划不符。档位 跑偏

## #14
- 想查：Sean Baker｜c3（限定：Florida, 1968）；计划不符
- 查询：Sean Baker director birthplace Florida born 1968
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、计划不符。档位 跑偏

## #15
- 想查：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia birthplace born
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：Sean Baker｜c3（限定：1968, Florida, Miami）
- 查询：Sean Baker director born 1968 Florida Miami
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #17
- 想查：Sean Baker｜c3
- 查询：Sean Baker director Wikipedia
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：Sean Baker｜c3（限定：1968, Florida）
- 查询：Sean Baker director born 1968 Florida
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #19
- 想查：Sean Baker｜c3（限定：1968, Miami, Florida）
- 查询：Sean Baker director born 1968 Miami Florida
- 返回：新 0 旧 0
- 处理：无
- 答案链：—（相连：Anora[c1]、Sean Baker[c3]）
- 状态：c1 ✔(E1@11) c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

