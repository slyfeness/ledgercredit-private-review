# 233__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：30-man elimination match tag team champions MMA backgrounds wrestler eliminated
- 返回：新 5 旧 0
- 处理：排除 Elimination Chamber matches（They use a 4‑6 wrestler format, not a 30‑man elimination match.；依据 条件 c1；理由成立）；排除 WWE matches（WWE events referenced are not 30‑man elimination matches.；依据 条件 c1；理由不成立）
- 答案链：—（相连：AEW Dynamite[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索、放过正确线索。档位 有进展

## #2
- 想查：未知｜c1 A
- 查询：30 man elimination match AEW Dynamite tag team championship
- 返回：新 4 旧 1
  - E1@2 [47361] Kenny Omega 与 “Hangman” Adam Page 曾共同获得 AEW 世界双打冠军。（关于 Kenny Omega；c2+；直接）
  - E2@2 [47361] The Young Bucks 是著名双打组合，并曾获得 AEW 世界双打冠军。（关于 The Young Bucks；c2+；直接）
  - E3@2 [47361] FTR 是著名双打组合，曾在 2020 年的 All Out 赛事中夺得 AEW 世界双打冠军。（关于 FTR；c2+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会
- 答案链：—（相连：AEW Dynamite[c1 c5]、2021[c1]、AEW[c1 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过正确线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c4 A
- 查询：AEW Dynamite 30 man elimination match tag team champions 2021
- 返回：新 2 旧 3
  - E1@3 [51157] Johnny Gargano 与 Tommaso Ciampa 曾共同获得 WWE Tag Team Championship。（关于 Johnny Gargano；c2+；直接）
  - E2@3 [51157] Angelo Dawkins 与 Montez Ford 曾共同获得 WWE Tag Team Championship。（关于 Angelo Dawkins；c2+；直接）
  - E3@3 [51157] Alex Shelley 与 Chris Sabin 曾共同获得 WWE Tag Team Championship。（关于 Alex Shelley；c2+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #4
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：2020 2021；King of the Ring）
- 查询：AEW 30 man elimination match King of the Ring 2020 2021 tag team
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询："30-man" elimination match AEW Dynamite episode tag team champions
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：AEW King of the Ring[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c1 A（限定：2020 2021）
- 查询：AEW King of the Ring 2020 2021 30 man tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：根据线索，这看起来可能来自AEW Dynamite。
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #7
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：January 2020）
- 查询：AEW Dynamite January 2020 Dynamite tag team champions elimination match
- 返回：新 1 旧 4
- 处理：E1@2 现在采纳
- 答案链：Kenny Omega（相连：Kenny Omega[c1 c2 c3 c5]、AEW Dynamite[c1 c5]、"Hangman" Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2) c3 ○ c4 ○ c5 ○ A ✔(E1@2)
- 机制：有进展、自加限定、改正。档位 有进展（两遍不一致，低置信）

## #8
- 想查：未知｜c1 c2 c3 c4 A
- 查询：AEW Dynamite January 21 2020 Kenny Omega Adam Page tag team champions 30 man match
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：AEW Dynamite[c1]、30-man King of the Ring tournament[c1]、Kenny Omega[c1 c2 c3 c5]、"Hangman" Adam Page[c2]）
- 状态：c1 ○ c2 ✔(E1@2) c3 ○ c4 ○ c5 ○ A ✔(E1@2)
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #9
- 想查：未知｜c1 A
- 查询：AEW Dynamite January 2020 30 man King of the Ring tournament elimination
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #11
- 想查：未知｜A c1 c2 c3 c4
- 查询：AEW Dynamite January 2020 January 2021 Dynamite 30 man elimination tag team champions Kenny Omega Adam Page
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：Kenny Omega[c2]）
- 状态：c1 ○ c2 ✔(E1@2) c3 ○ c4 ○ c5 ○ A ✔(E1@2)
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #12
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：AEW Dynamite 2020 Dynamite 30 man elimination match King of the Ring 30 man
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：Kenny Omega[c1 c3 c5]）
- 状态：c1 ○ c2 ✔(E1@2) c3 ○ c4 ○ c5 ○ A ✔(E1@2)
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #13
- 想查：未知｜c1 c2 c3 c4 A（限定：January 2020 January 2021）
- 查询：AEW Dynamite January 2020 January 2021 30 man elimination match winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：Kenny Omega[c2 c3 c4]、AEW Dynamite[c1 c5]、AEW[c5]）
- 状态：c1 ○ c2 ✔(E1@2) c3 ○ c4 ○ c5 ○ A ✔(E1@2)
- 机制：原地打转、自加限定。档位 跑偏

## #14
- 想查：未知｜c1 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match King of the Ring tournament
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c5]、AEW King of the Ring[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #15
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #16
- 想查：未知｜A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #17
- 想查：未知｜A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：AEW Dynamite[c1 c5]、30-man elimination match[c1 c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：这可能是AEW Dynamite的节目。
- 机制：原地打转、无据断言。档位 无进展（两遍不一致，低置信）

## #18
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four tag team
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

