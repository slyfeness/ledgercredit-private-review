# 233__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：30-man elimination match tag team champions MMA backgrounds wrestler eliminated
- 返回：新 5 旧 0
  - E1@1 [38582] Angle 在比赛中未能完成任何一次淘汰。（关于 Kurt Angle；c3−；直接）
- 处理：E1@1 没理会；排除 Elimination Chamber matches（They are WWE matches with a 4‑6 wrestler format, not a 30‑man elimination match.；依据 条件 c1；理由成立）；排除 WWE matches（The standard format does not match the required 30‑man elimination match.；依据 条件 c1；理由不成立）
- 答案链：—（相连：30-man elimination match[c1]、AEW Dynamite[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索、放过正确线索。档位 有进展

## #2
- 想查：未知｜A
- 查询：30 man elimination match AEW Dynamite tag team championship
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜A c1 c2 c4（限定：2021）
- 查询：AEW Dynamite 30 man elimination match tag team champions 2021
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1 c2 A（限定：2020 2021；King of the Ring）
- 查询：AEW 30 man elimination match King of the Ring 2020 2021 tag team
- 返回：新 2 旧 3
  - E1@4 [18643] 2020 年的皇家争夺赛是一场在 2020 年 1 月 26 日举行的 30 人淘汰赛。（关于 2020 Royal Rumble；c1+；推断）
  - E2@4 [18643] 在 2020 年皇家争夺赛中，Drew McIntyre 淘汰了 Roman Reigns。（关于 Roman Reigns；c2−；直接）
  - E3@4 [18643] Drew McIntyre 是淘汰 Roman Reigns 的选手。（关于 Drew McIntyre；A+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #5
- 想查：未知｜c1 c2 c4 A
- 查询："30-man" elimination match AEW Dynamite episode tag team champions
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：AEW King of the Ring 30-man tournament[c1]、Dynamite 30 Man[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c1 A（限定：2020 2021）
- 查询：AEW King of the Ring 2020 2021 30 man tournament winner
- 返回：新 0 旧 5
- 处理：E1@4 现在采纳
- 答案链：—（相连：AEW Dynamite[c1 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展

## #7
- 想查：未知｜c1 A（限定：January 2020）
- 查询：AEW Dynamite January 2020 Dynamite tag team champions elimination match
- 返回：新 1 旧 4
- 处理：无
- 答案链：Kenny Omega（相连：AEW Dynamite[c1]、Hangman Adam Page[c2]、AEW tag team champions (Kenny Omega & Hangman Adam Page)[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜A
- 查询：AEW Dynamite January 21 2020 Kenny Omega Adam Page tag team champions 30 man match
- 返回：新 0 旧 5
- 处理：排除 30-man elimination match（search results didn't provide specific information；依据 无依据；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #9
- 想查：未知｜A
- 查询：AEW Dynamite January 2020 30 man King of the Ring tournament elimination
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c5]、AEW[c1 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜A c1 c3
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results
- 返回：新 1 旧 4
- 处理：无
- 答案链：Kenny Omega（相连：Kenny Omega[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #11
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：January 2021）
- 查询：AEW Dynamite January 2020 January 2021 Dynamite 30 man elimination tag team champions Kenny Omega Adam Page
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：Hangman Adam Page[c2]、AEW World Tag Team Championship[c2]、Kenny Omega[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #12
- 想查：未知｜c1 A
- 查询：AEW Dynamite 2020 Dynamite 30 man elimination match King of the Ring 30 man
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：30-man elimination match[c1]、AEW Dynamite[c5]、Kenny Omega[c3]、Hangman Adam Page[c2]、AEW World Tag Team Championship[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、改正。档位 无进展

## #13
- 想查：未知｜c1 c3 A
- 查询：AEW Dynamite January 2020 January 2021 30 man elimination match winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：Kenny Omega[c3]、AEW Dynamite[c1 c5]、AEW[c1 c5]、30-man elimination match[c1]、Hangman Adam Page[c2]、AEW World Tag Team Championship[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #14
- 想查：未知｜c1 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match King of the Ring tournament
- 返回：新 1 旧 4
- 处理：无
- 答案链：Kenny Omega（相连：AEW Dynamite[c1]、Kenny Omega[c3]、AEW[c1 c5]、30-man elimination match[c1]、Hangman Adam Page[c2]、AEW World Tag Team Championship[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #15
- 想查：未知｜c1 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：AEW Dynamite[c1 c5]、AEW[c5]、Kenny Omega[c3]、30-man elimination match[c1]、Hangman Adam Page[c2]、AEW World Tag Team Championship[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：未知｜A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c3 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：未知｜c1 c3 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1]、30-man elimination match[c1]、AEW King of the Ring 30-man tournament[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：未知｜c1 c2 c3 c4 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four tag team
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

