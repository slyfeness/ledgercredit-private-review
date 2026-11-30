# 506__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c5 A
- 查询：short film 2018 13 minutes mom theatre audition son one-shot Alexa Mini
- 返回：新 5 旧 0
  - E1@1 [82431] 标题表明这些短片只有一分钟长，不满足13分钟的条件。（关于 《10 Fantastic Short Films That Are Only A Minute Long》；c3−；直接）
  - E2@1 [82431] Filminute每年挑战在60秒内讲述故事，说明短片时长为1分钟，不满足13分钟的条件。（关于 Filminute；c3−；直接）
  - E3@1 [50041] 《The Signalman》时长为15分钟，不是13分钟。（关于 The Signalman；c3−；直接）
  - E4@1 [37318] 短片《Maude》时长为 10 分钟。（关于 短片《Maude》；c3−；直接）
  - E5@1 [37318] 短片《Baby Brother》时长为 14 分钟。（关于 短片《Baby Brother》；c3−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c5
- 查询：short film one shot Alexa Mini director architect 2018
- 返回：新 5 旧 0
  - E1@2 [77294] 该短片的年份为 2022 年，不是 2018 年（关于 短片《Arquitectura emocional 1959》；c2−；直接）
  - E2@2 [77294] 该短片的时长为 30 分钟，不是 13 分钟（关于 短片《Arquitectura emocional 1959》；c3−；直接）
  - E3@2 [85742] 《The Giverny Document》于 2018 年制作。（关于 The Giverny Document；c2+；直接）
  - E4@2 [85742] 《Magic Hour》于 2018 年制作。（关于 Magic Hour；c2+；直接）
  - E5@2 [85742] 《Detour》于 2018 年制作。（关于 Detour；c2+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 采纳；E4@2 采纳；E5@2 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #3
- 想查：未知｜c2 c4 c5
- 查询：short film mom audition son one take 2018
- 返回：新 3 旧 2
  - E1@3 [66975] 《Thunder Road》使用了单镜头连续拍摄。（关于 Thunder Road；c5+；直接）
  - E2@3 [66975] 《Rope》是用多个长镜头拍摄的，而不是单镜头连续拍摄。（关于 Rope；c5−；直接）
  - E3@3 [66975] 《Thunder Road》时长13分钟。（关于 Thunder Road；c3+；直接）
  - E4@3 [51334] 该短片于 2018 年制作。（关于 短片《Patision Avenue》；c2+；直接）
  - E5@3 [51334] 该短片采用一次长镜头拍摄。（关于 短片《Patision Avenue》；c5+；直接）
  - E6@3 [51334] 该短片使用 Alexa Mini 摄像机拍摄。（关于 短片《Patision Avenue》；c5+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 采纳；E5@3 采纳；E6@3 采纳
- 答案链：短片《Patision Avenue》（相连：短片《Patision Avenue》[c2 c3 c5 c6]、Thanasis Neofotistos[c1]）
- 状态：c1 ○ c2 ✔(E4@3) c3 ○ c4 ○ c5 ✔(E5@3,E6@3) c6 ○ c7 ○ A ✔(E4@3,E5@3,E6@3)
- 机制：有进展、放过线索。档位 有进展

## #4
- 想查：Patision Avenue｜c1 A
- 查询：Patision Avenue Thanasis Neofotistos director architect
- 返回：新 4 旧 1
  - E1@4 [89480] 短片 PATISION AVENUE 于 2018 年制作。（关于 Patision Avenue；c2+；直接）
  - E2@4 [89480] 短片 PATISION AVENUE 时长 13 分钟。（关于 Patision Avenue；c3+；直接）
  - E3@4 [89480] 短片的名称是 PATISION AVENUE。（关于 Patision Avenue；A+；直接）
  - E4@4 [66663] 该短片于 2018 年制作。（关于 Patision Avenue；c2+；推断）
  - E5@4 [66663] 该短片时长 13 分钟。（关于 Patision Avenue；c3+；推断）
  - E6@4 [66663] 短片的名称是《Leoforos Patision》。（关于 Patision Avenue；A+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳；E6@4 采纳
- 答案链：短片《Patision Avenue》（相连：Thanasis Neofotistos[c1]、短片《Patision Avenue》[c2 c3 c5 c6]）
- 状态：c1 ○ c2 ✔(E1@4,E4@3,E4@4) c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E5@3,E6@3) c6 ○ c7 ○ A ✔(E3@4,E6@4)
- 机制：有进展。档位 有进展

## #5
- 想查：未知｜c7
- 查询：Patision Avenue Leoforos Patision sound designer music education skip
- 返回：新 3 旧 2
- 处理：无
- 答案链：短片《Patision Avenue》（相连：Thanasis Neofotistos[c1]、短片《Patision Avenue》[c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ✔(E1@4,E4@3,E4@4) c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E5@3,E6@3) c6 ○ c7 ○ A ✔(E3@4,E6@4)
- 机制：—。档位 无进展

## #6
- 想查：Patision Avenue｜c4
- 查询：Patision Avenue Leoforos Patision plot mom audition son theatre play
- 返回：新 3 旧 2
- 处理：排除 sound designer（No specific information found about the sound designer skipping half a year of music education, so it may not satisfy condition c7；依据 条件 c7；理由不成立）
- 答案链：短片《Patision Avenue》（相连：短片《Patision Avenue》[c2 c3 c4 c5 c6 A]、Thanasis Neofotistos[c1]）
- 状态：c1 ○ c2 ✔(E1@4,E4@3,E4@4) c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E5@3,E6@3) c6 ○ c7 ○ A ✔(E3@4,E6@4)
- 机制：放过线索。档位 无进展

## #7
- 想查：未知｜c7（限定：composer）
- 查询：Patision Avenue sound designer composer music education
- 返回：新 5 旧 0
- 处理：无
- 答案链：短片《Patision Avenue》（相连：Thanasis Neofotistos[c1]、短片《Patision Avenue》[c2 c3 c4 c5 c6]、Alexa Mini[c5]、Marina Symeou[c4]）
- 状态：c1 ○ c2 ✔(E1@4,E4@3,E4@4) c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E5@3,E6@3) c6 ○ c7 ○ A ✔(E3@4,E6@4)
- 机制：原地打转、自加限定。档位 跑偏

