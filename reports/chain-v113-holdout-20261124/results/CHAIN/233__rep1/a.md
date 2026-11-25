# 233__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5（限定：before 2022）
- 查询：30-man elimination match tag team champions MMA backgrounds wrestler eliminated
- 返回：新 5 旧 0
- 处理：排除 WWE Elimination Chamber match（参赛人数不符，非30人；依据 条件 c1；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #2
- 想查：未知｜c1（限定：AEW（如 Dynamite）举办的 30 人淘汰赛）
- 查询：30 man elimination match AEW Dynamite tag team championship
- 返回：新 4 旧 1
  - E1@2 [47361] Kenny Omega 曾与 “Hangman” Adam Page 共同获得 AEW 世界双打冠军。（关于 Kenny Omega；c2+；直接）
  - E2@2 [47361] Adam Page 曾与 Kenny Omega 共同获得 AEW 世界双打冠军。（关于 Adam Page；c2+；直接）
  - E3@2 [47361] The Young Bucks（Matt Jackson 与 Nick Jackson）曾获得 AEW 世界双打冠军。（关于 The Young Bucks；c2+；直接）
  - E4@2 [47361] FTR（Dax Harwood 与 Cash Wheeler）曾获得 AEW 世界双打冠军。（关于 FTR；c2+；直接）
  - E5@2 [47361] SoCal Uncensored（Christopher Daniels 与 Frankie Kazarian）曾获得 AEW 世界双打冠军。（关于 SoCal Uncensored；c2+；直接）
  - E6@2 [47361] Lucha Brothers（Pentagón Jr. 与 Rey Fénix）曾获得 AEW 世界双打冠军。（关于 Lucha Brothers；c2+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过正确线索。档位 跑偏

## #3
- 想查：未知｜c1（限定：AEW Dynamite 30-man elimination match in 2021）
- 查询：AEW Dynamite 30 man elimination match tag team champions 2021
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1（限定：AEW 30-man elimination matches in 2020 or 2021）
- 查询：AEW 30 man elimination match King of the Ring 2020 2021 tag team
- 返回：新 2 旧 3
  - E1@4 [18643] 2020 年皇家大乱斗是一场于 2020 年 1 月 26 日举行的职业摔跤付费电视赛事。（关于 2020 年皇家大乱斗；c1+；推断）
  - E2@4 [18643] 在 2020 年皇家大乱斗的男子赛中，德鲁·麦金泰尔通过最后淘汰罗马·雷恩斯获得胜利。（关于 德鲁·麦金泰尔；无条件；直接）
- 处理：E1@4 没理会；E2@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #5
- 想查：未知｜c1（限定：AEW Dynamite 赛事中的 30 人淘汰赛）
- 查询："30-man" elimination match AEW Dynamite episode tag team champions
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c1（限定：AEW King of the Ring 2020 or 2021 (30-man tournament)）
- 查询：AEW King of the Ring 2020 2021 30 man tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c1（限定：AEW Dynamite January 2020 30-man elimination match）
- 查询：AEW Dynamite January 2020 Dynamite tag team champions elimination match
- 返回：新 1 旧 4
- 处理：E1@2 现在采纳；E2@2 现在采纳
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展

## #8
- 想查：未知｜c1（限定：2020年1月21日 AEW Dynamite 的 30 人淘汰赛）
- 查询：AEW Dynamite January 21 2020 Kenny Omega Adam Page tag team champions 30 man match
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #9
- 想查：未知｜c1（限定：AEW Dynamite January 2020 King of the Ring tournament (30-man elimination match)）
- 查询：AEW Dynamite January 2020 30 man King of the Ring tournament elimination
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #10
- 想查：未知｜c1 c3（限定：AEW Dynamite 2020年1月的 30 人淘汰赛）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #11
- 想查：未知｜c3（限定：AEW Dynamite January 2020 (or January 2021) 30-man elimination match）
- 查询：AEW Dynamite January 2020 January 2021 Dynamite 30 man elimination tag team champions Kenny Omega Adam Page
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #12
- 想查：未知｜c1 c3（限定：AEW Dynamite 30-man elimination match in 2020）
- 查询：AEW Dynamite 2020 Dynamite 30 man elimination match King of the Ring 30 man
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #13
- 想查：未知｜c3（限定：AEW Dynamite 30-man elimination match in January 2020 or January 2021）
- 查询：AEW Dynamite January 2020 January 2021 30 man elimination match winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #14
- 想查：未知｜c1 c3（限定：AEW Dynamite January 2020 30-man King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match King of the Ring tournament
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #15
- 想查：未知｜c1 c3（限定：AEW Dynamite January 2020 30-man King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #16
- 想查：未知｜c3（限定：AEW Dynamite January 2020 30-man King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #17
- 想查：未知｜c1 c3（限定：AEW Dynamite January 2020 30-man King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #18
- 想查：未知｜c1 c3 c4 c5（限定：AEW Dynamite January 2020 30-man elimination match (King of the Ring)）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four tag team
- 返回：新 0 旧 0
- 处理：无
- 答案链：—（相连：Kenny Omega[c2]、Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2,E2@2) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

