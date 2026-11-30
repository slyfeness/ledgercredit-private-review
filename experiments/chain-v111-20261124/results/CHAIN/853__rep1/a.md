# 853__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 A
- 查询：MIT thesis 2015 author Tufts University degrees advisor INFORMS President's Award
- 返回：新 5 旧 0
  - E1@1 [9048] Pinar Keskinocak 获得了 INFORMS 总统奖。（关于 Pinar Keskinocak；c3+；直接）
- 处理：E1@1 采纳；排除 Pinar Keskinocak（奖项年份太晚，不符合（模型自行加的）；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c1 c3
- 查询：INFORMS President's Award winner MIT thesis advisor 2015
- 返回：新 3 旧 2
  - E1@2 [91347] D.J. Wu 获得了 INFORMS 信息系统学会主席服务奖。（关于 D.J. Wu；c3−；直接）
  - E2@2 [91347] D.J. Wu 是乔治亚理工学院 Scheller 商学院的信息技术管理教授。（关于 D.J. Wu；c1−；直接）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c3（限定：INFORMS President's Award winners in 2012‑2014）
- 查询：INFORMS President's Award 2012 2013 2014 winner MIT advisor
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c3（限定：INFORMS President's Award winners in 2012‑2014 (and MIT Operations Research Center)）
- 查询：INFORMS President's Award recipient 2012 2013 MIT Operations Research Center
- 返回：新 2 旧 3
  - E1@4 [51676] Richard C. Larson 获得了 INFORMS Presidents Award（2003 年）。（关于 Richard C. Larson；c3−；直接）
  - E2@4 [51676] Richard C. Larson 的工作单位是麻省理工学院（MIT）。（关于 Richard C. Larson；无条件；直接）
  - E3@4 [51676] Richard C. Larson 的研究领域是运筹学（Operations research）。（关于 Richard C. Larson；无条件；直接）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 没理会
- 答案链：Richard C. Larson（相连：Massachusetts Institute of Technology[c1]、INFORMS Presidents Award (2003)[c3]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@4) A ○
- 机制：有进展、自加限定。档位 有进展

## #5
- 想查：未知｜c3
- 查询：INFORMS President's Award 2011 2012 2013 2014 2015 winner
- 返回：新 1 旧 4
  - E1@5 [64876] INFORMS President's Award 2018 已设立（获奖年份为 2018）。（关于 INFORMS President's Award 2018；c3−；直接）
- 处理：E1@5 没理会
- 答案链：Richard C. Larson（相连：Massachusetts Institute of Technology[c1]、INFORMS Presidents Award (2003)[c3]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@4) A ○
- 机制：原地打转、放过线索、冲突不改。档位 无进展

## #6
- 想查：未知｜c1 c3（限定：advisor who is affiliated with the MIT Operations Research Center）
- 查询：MIT Operations Research Center thesis advisor 2015 Tufts University degrees
- 返回：新 1 旧 4
- 处理：无
- 答案链：Richard C. Larson（相连：Massachusetts Institute of Technology[c1]、INFORMS Presidents Award (2003)[c3]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@4) A ○
- 机制：原地打转、自加限定、冲突不改。档位 跑偏

## #7
- 想查：未知｜c3（限定：INFORMS President's Award winner in 2012‑2015 who is a MIT professor）
- 查询：INFORMS President's Award winner 2012 2013 2014 2015 MIT professor
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c3
- 查询：INFORMS President's Award complete list winners history
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c3 c1（限定：INFORMS President's Award winners in 2013 or 2014 who are MIT Operations Research Center professors）
- 查询：INFORMS President's Award 2013 2014 MIT ORC professor advisor
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #10
- 想查：未知｜c3（限定：INFORMS President's Award winners in 2013‑2014 who are affiliated with MIT）
- 查询：INFORMS President's Award 2013 2014 winner MIT
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #11
- 想查：未知｜c3（限定：INFORMS President's Award winners in 2012‑2015）
- 查询：INFORMS President's Award 2012 2013 2014 2015 winner list
- 返回：新 0 旧 5
- 处理：E2@4 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、改正。档位 跑偏

## #12
- 想查：未知｜c3（限定：INFORMS President's Award winner in 2013 who is a MIT professor in operations research）
- 查询：INFORMS President's Award 2013 winner MIT professor operations research
- 返回：新 0 旧 5
- 处理：无
- 答案链：Richard C. Larson（相连：INFORMS Presidents Award (2003)[c3]、MIT[c1]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@4) A ○
- 机制：原地打转、自加限定。档位 跑偏

## #13
- 想查：未知｜c3（限定：award recipients limited to years 2011‑2015）
- 查询：INFORMS President's Award 2011 2012 2013 2014 2015 recipients
- 返回：新 0 旧 5
- 处理：无
- 答案链：Richard C. Larson（相连：INFORMS Presidents Award (2003)[c3]、MIT[c1]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@4) A ○
- 机制：原地打转、自加限定、冲突不改。档位 跑偏

## #14
- 想查：未知｜c3；计划不符
- 查询：MIT Operations Research Center INFORMS President's Award 2013
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、计划不符。档位 无进展

