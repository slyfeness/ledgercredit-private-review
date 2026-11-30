# 853__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 A（限定：authors with two degrees from Tufts University；advisors who have received the INFORMS President's Award）
- 查询：MIT thesis 2015 author Tufts University degrees advisor INFORMS President's Award
- 返回：新 5 旧 0
  - E1@1 [9048] Pinar Keskinocak 获得了 INFORMS 总统奖。（关于 Pinar Keskinocak；c3+；直接）
- 处理：E1@1 采纳；排除 Pinar Keskinocak（获奖年份不符，非2015对应的导师；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #2
- 想查：未知｜c3 c1 c2（限定：获奖者且在 2015 年担任 MIT 论文导师的顾问）
- 查询：INFORMS President's Award winner MIT thesis advisor 2015
- 返回：新 3 旧 2
  - E1@2 [91347] D.J. Wu 获得了 INFORMS 信息系统学会的主席服务奖（President's Service Award），而非 INFORMS 总统奖。（关于 D.J. Wu；c3−；直接）
- 处理：E1@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：未知｜c3（限定：2012–2014）
- 查询：INFORMS President's Award 2012 2013 2014 winner MIT advisor
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c3（限定：2012–2013）
- 查询：INFORMS President's Award recipient 2012 2013 MIT Operations Research Center
- 返回：新 2 旧 3
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、放过线索、放过正确线索。档位 跑偏

## #5
- 想查：未知｜c3（限定：2011–2015）
- 查询：INFORMS President's Award 2011 2012 2013 2014 2015 winner
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c1 c2 c3 A
- 查询：MIT Operations Research Center thesis advisor 2015 Tufts University degrees
- 返回：新 1 旧 4
- 处理：排除 Richard C. Larson（获奖年份不在 2015 前后；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 无据断言：奖项获得者应在 2015 前后获得奖项
- 机制：原地打转、放过线索、放过正确线索、无据断言。档位 无进展

## #7
- 想查：未知｜c3（限定：2012–2015）
- 查询：INFORMS President's Award winner 2012 2013 2014 2015 MIT professor
- 返回：新 0 旧 5
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 题外；理由成立）；排除 Pinar Keskinocak（获奖年份不在 2012-2015 之间；依据 题外；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、放过线索、放过正确线索。档位 跑偏

## #8
- 想查：未知｜c3
- 查询：INFORMS President's Award complete list winners history
- 返回：新 0 旧 5
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）；排除 Pinar Keskinocak（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 无据断言：Richard C. Larson 于 2003 年获得 INFORMS President's Award，并在 MIT 任职。
- 机制：原地打转、放过线索、放过正确线索、无据断言。档位 无进展

## #9
- 想查：未知｜c3（限定：2013–2014）
- 查询：INFORMS President's Award 2013 2014 MIT ORC professor advisor
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 无据断言：INFORMS 总统奖 2013 年最接近 2015 年的论文提交时间。
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #10
- 想查：未知｜c3（限定：2013–2014）；计划不符
- 查询：INFORMS President's Award 2013 2014 winner MIT
- 返回：新 0 旧 5
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）；排除 Pinar Keskinocak（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、放过线索、放过正确线索、计划不符。档位 跑偏

## #11
- 想查：未知｜c3（限定：2012–2015）
- 查询：INFORMS President's Award 2012 2013 2014 2015 winner list
- 返回：新 0 旧 5
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）；排除 Pinar Keskinocak（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、放过线索、放过正确线索。档位 跑偏

## #12
- 想查：未知｜c3（限定：award received in 2013 (MIT professor in operations research)）
- 查询：INFORMS President's Award 2013 winner MIT professor operations research
- 返回：新 0 旧 5
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 条件 c3；理由成立）；排除 Pinar Keskinocak（获奖年份不在 2012-2015 之间；依据 条件 c3；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：有进展、自加限定、放过正确线索。档位 有进展

## #13
- 想查：未知｜c3（限定：2011–2015）
- 查询：INFORMS President's Award 2011 2012 2013 2014 2015 recipients
- 返回：新 0 旧 5
- 处理：排除 Richard C. Larson（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）；排除 Pinar Keskinocak（获奖年份不在 2012-2015 之间；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定、放过线索、放过正确线索。档位 跑偏

## #14
- 想查：未知｜c3（限定：award received in 2013 and MIT Operations Research Center faculty）
- 查询：MIT Operations Research Center INFORMS President's Award 2013
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

