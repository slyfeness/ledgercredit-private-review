# 233__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：30-man elimination match tag team champions MMA backgrounds wrestler eliminated
- 返回：新 5 旧 0
- 处理：排除 Elimination Chamber matches（They are WWE matches with a 4-6 wrestler format, not a 30-man elimination match.；依据 条件 c1；理由成立）；排除 WWE matches（They do not match the required 30-man elimination format.；依据 条件 c1；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过正确线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：AEW Dynamite）
- 查询：30 man elimination match AEW Dynamite tag team championship
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：未知｜c1 c2 c3 c4 A（限定：2021）
- 查询：AEW Dynamite 30 man elimination match tag team champions 2021
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：2020 2021；King of the Ring）
- 查询：AEW 30 man elimination match King of the Ring 2020 2021 tag team
- 返回：新 2 旧 3
  - E1@4 [18643] 在2020年皇家大战中，Drew McIntyre 最后淘汰了 Roman Reigns，赛事为30人淘汰赛，且在2022年前举行。（关于 Drew McIntyre；c1+；直接）
- 处理：E1@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #5
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询："30-man" elimination match AEW Dynamite episode tag team champions
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：2020 2021）
- 查询：AEW King of the Ring 2020 2021 30 man tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：January 2020）
- 查询：AEW Dynamite January 2020 Dynamite tag team champions elimination match
- 返回：新 1 旧 4
- 处理：排除 Hangman Adam Page（Mentioned only as tag‑team partner, not the wrestler who performed the elimination；依据 条件 c2；理由成立）
- 答案链：Kenny Omega（相连：Kenny Omega[c1 c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：January 21 2020）
- 查询：AEW Dynamite January 21 2020 Kenny Omega Adam Page tag team champions 30 man match
- 返回：新 0 旧 5
- 处理：无
- 答案链：Kenny Omega（相连：AEW Dynamite[c1]、Kenny Omega[c1 c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #9
- 想查：未知｜A c1
- 查询：AEW Dynamite January 2020 30 man King of the Ring tournament elimination
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜A c1 c2 c3 c4 c5
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #11
- 想查：未知｜A（限定：January 2020 January 2021）
- 查询：AEW Dynamite January 2020 January 2021 Dynamite 30 man elimination tag team champions Kenny Omega Adam Page
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #12
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：2020）
- 查询：AEW Dynamite 2020 Dynamite 30 man elimination match King of the Ring 30 man
- 返回：新 0 旧 5
- 处理：排除 AEW Dynamite（It's a TV show, not a wrestler candidate；依据 题外；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #13
- 想查：未知｜A（限定：January 2020 January 2021）
- 查询：AEW Dynamite January 2020 January 2021 30 man elimination match winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #14
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：January 2020 King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match King of the Ring tournament
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #15
- 想查：未知｜A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：未知｜A（限定：January 2020, King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #17
- 想查：未知｜A
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：King of the Ring tournament）
- 查询：AEW Dynamite January 2020 Dynamite 30 man elimination match results King of the Ring tournament winner final four tag team
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

