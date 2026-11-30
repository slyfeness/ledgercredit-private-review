# 116__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：Oscar winner 1965-1975 born 1930s immigrant parents spouse suicide 1990s child prison assault
- 返回：新 5 旧 0
  - E1@1 [44833] Hackman 于 1972 年凭《The French Connection》获得奥斯卡最佳男主角奖。（关于 Gene Hackman；c2+；直接）
  - E2@1 [44833] Hackman 在新墨西哥州圣菲去世，而其出生地是加利福尼亚州圣贝纳迪诺，未在同一城市去世。（关于 Gene Hackman；c4−；直接）
- 处理：E1@1 没理会；E2@1 没理会；排除 Al Pacino（Born in 1940 (not the 1930s) and lacks evidence of a spouse suicide in the 1990s or a child’s prison sentence.；依据 条件 c1 c3 c5；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：celebrity）
- 查询：celebrity spouse suicide 1990s child prison assault Oscar winner
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：未知｜c3 c5 A（限定：actor）
- 查询：actor wife suicide 1990s child prison sentence assault
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：Oscar winner 1965 1970 1975 immigrant parents wife suicide 1990s died 2000s
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：未知｜c5 A（限定：actor）
- 查询：actor child sentenced prison assault 2000 2010
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：actor）
- 查询：actor wife suicide 1990s two children
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：actor born 1930s Italian parents Oscar 1968 1970 1971 1972 1973 1974 1975
- 返回：新 2 旧 3
  - E1@7 [43354] Al Pacino 于 1940 年出生，不符合“1930 年代出生”这一条件。（关于 Al Pacino；c1−；直接）
  - E2@7 [43354] 文中只提到 Pacino 获得了奥斯卡提名，而没有获奖，故不满足“1965‑1975 年间获得奥斯卡”这一条件。（关于 Al Pacino；c2−；直接）
- 处理：E1@7 采纳；E2@7 没理会；排除 Al Pacino（Born in 1940, not in the 1930s, so does not satisfy condition c1.；依据 条件 c1；理由成立）
- 答案链：Robert De Niro
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #8
- 想查：Robert De Niro｜c1 c2 A（限定：1943）
- 查询：Robert De Niro Oscar winner born 1943 immigrant parents
- 返回：新 4 旧 1
  - E1@8 [71762] 罗伯特·德尼罗在1974年获得奥斯卡最佳男配角奖。（关于 Robert De Niro；c2+；直接）
  - E2@8 [3737] Robert De Niro 出生于 1943 年，不符合 1930 年代出生的条件。（关于 Robert De Niro；c1−；直接）
  - E3@8 [3737] Robert De Niro 于 1974 年凭《教父2》获得最佳男配角奥斯卡奖，满足 1965‑1975 获奖条件。（关于 Robert De Niro；c2+；直接）
  - E4@8 [13932] Scorsese directed De Niro to an Oscar-winning performance as boxer Jake LaMotta in Raging Bull (1980)。（关于 Robert De Niro；c2−；直接）
  - E5@8 [52884] 罗伯特·德尼罗是奥斯卡奖得主。（关于 Robert De Niro；c2+；直接）
- 处理：E1@8 没理会；E2@8 没理会；E3@8 没理会；E4@8 没理会；E5@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：自加限定、放过线索。档位 跑偏

## #9
- 想查：未知｜c3 A（限定：1994 1995 1996 1997 1998 1999；wife）
- 查询：actor wife suicide 1994 1995 1996 1997 1998 1999
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #10
- 想查：未知｜c1 c2 A（限定：1932 1933 1934 1935 1936 1937 1938 1939）
- 查询：Oscar winner full birth name 1932 1933 1934 1935 1936 1937 1938 1939
- 返回：新 5 旧 0
  - E1@10 [4241] Luise Rainer 于 1910 年 1 月 12 日出生，未在 1930 年代出生。（关于 Luise Rainer；c1−；直接）
  - E2@10 [4241] Luise Rainer 在 1937 年和 1938 年获得奥斯卡奖，未在 1965‑1975 年间获奖。（关于 Luise Rainer；c2−；直接）
- 处理：E1@10 没理会；E2@10 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #11
- 想查：未知｜c5
- 查询：actor child assault prison sentence 2005 2006 2007 2008 2009 2010
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：未知｜c2
- 查询：Oscar Best Actor 1968 1969 winner
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜A（限定：1968）
- 查询：Oscar winner 1968 actor born 1930s died 2000s
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #14
- 想查：未知｜c5 A（限定：actor）
- 查询：actor child sentenced prison assault 2000 2001 2002 2003 2004 2005 2006
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #15
- 想查：未知｜c2 c3 A（限定：1968）
- 查询：Oscar winner 1968 actor wife suicide
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #16
- 想查：未知｜c1 c2 A
- 查询：Oscar winner 1969 actor born 1930s immigrant parents
- 返回：新 2 旧 3
- 处理：无
- 答案链：Dustin Hoffman（相连：Dustin Hoffman[c1 c2]、Los Angeles, California[c4]、Jake Hoffman[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：Dustin Hoffman｜c3 A
- 查询：Dustin Hoffman wife suicide 1990s children Jake
- 返回：新 2 旧 3
- 处理：无
- 答案链：Dustin Hoffman（相连：Dustin Hoffman[c1 c2 c3 c4 c5]、Los Angeles, California[c1 c4]、Oscar[c2]、Paula Susan Hoffman[c3]、Jake Hoffman[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #18
- 想查：未知｜c3 c5 A（限定：first wife Paula Susan）
- 查询：Dustin Hoffman first wife Paula Susan children Jake Rachel
- 返回：新 2 旧 3
- 处理：无
- 答案链：Dustin Hoffman（相连：Dustin Hoffman[c1 c2]、Los Angeles, California[c1 c4]、Oscar[c2]、Paula Susan Hoffman[c3]、Jake Hoffman[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #19
- 想查：未知｜c3 c5 A（限定：actors）
- 查询：Dustin Hoffman wife Paula actors children
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

