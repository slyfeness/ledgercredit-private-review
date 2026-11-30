# 116__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c5 c7 A
- 查询：Oscar winner 1965-1975 born 1930s immigrant parents spouse suicide 1990s child prison assault
- 返回：新 5 旧 0
  - E1@1 [34118] Al Pacino was born in 1940, which is not in the 1930s.（关于 Al Pacino；c1−；直接）
  - E2@1 [18111] Al Pacino 于 1940 年出生，不在 1930 年代（关于 Al Pacino；c1−；直接）
  - E3@1 [44833] Gene Hackman 于 1930 年 1 月 30 日出生于加利福尼亚州圣贝纳迪诺，满足出生于 1930 年代的条件。（关于 Gene Hackman；c1+；直接）
  - E4@1 [44833] Gene Hackman 于 1972 年凭借《法国贩毒网》获得奥斯卡最佳男主角奖，满足在 1965 至 1975 年间获得奥斯卡的条件。（关于 Gene Hackman；c3+；直接）
  - E5@1 [54176] Al Pacino 于 1940 年出生，不满足出生于 1930 年代的条件。（关于 Al Pacino；c1−；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 没理会；E4@1 没理会；E5@1 采纳；排除 Al Pacino（Born in 1940, not the 1930s, and lacks spouse suicide and child's prison sentence information；依据 条件 c1 c5 c7；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 无据断言：搜索没有找到关于配偶在 1990 年代自杀或子女监禁的具体信息。
- 机制：有进展、放过线索、无据断言。档位 有进展

## #2
- 想查：未知｜c3 c5 c7 A（限定：celebrity）
- 查询：celebrity spouse suicide 1990s child prison assault Oscar winner
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：spouse (who committed suicide in the 1990s)[c5]、child (who was sentenced to a few months in prison for assault between 2000 and 2010)[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：spouse (who committed suicide in the 1990s)｜c5（限定：actor）；child (who was sentenced to a few months in prison for assault between 2000 and 2010)｜c7（限定：actor）
- 查询：actor wife suicide 1990s child prison sentence assault
- 返回：新 3 旧 2
  - E1@3 [8817] Robert Blake的妻子在2001年被谋杀，未在1990年代自杀。（关于 Robert Blake的妻子；c5−；推断）
  - E2@3 [8817] 标题中提到Robert Blake的妻子被谋杀，未在1990年代自杀。（关于 Robert Blake的妻子；c5−；推断）
- 处理：E1@3 没理会；E2@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 无据断言：在1965至1975年间获得奥斯卡。；在2000年代在出生的同一城市去世。
- 机制：自加限定、无据断言。档位 跑偏

## #4
- 想查：未知｜c2 c3 c5 c6（限定：1965 1970 1975）
- 查询：Oscar winner 1965 1970 1975 immigrant parents wife suicide 1990s died 2000s
- 返回：新 1 旧 4
  - E1@4 [98014] Peter Falk 在 1965-1975 年间未获得奥斯卡（仅在 1961、1962 年获得提名）。（关于 Peter Falk；c3−；推断）
  - E2@4 [98014] John Cassavetes 在 1975 年仅获得导演提名，未在 1965-1975 年间获得奥斯卡。（关于 John Cassavetes；c3−；推断）
  - E3@4 [98014] Gena Rowlands 在 2016 年获得荣誉奥斯卡，未在 1965-1975 年间获得奥斯卡。（关于 Gena Rowlands；c3−；推断）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #5
- 想查：child (who was sentenced to a few months in prison for assault between 2000 and 2010)｜c7（限定：actor）
- 查询：actor child sentenced prison assault 2000 2010
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c4 c5（限定：actor）
- 查询：actor wife suicide 1990s two children
- 返回：新 5 旧 0
  - E1@6 [76262] Val Kilmer 与配偶共同拥有两个孩子。（关于 Val Kilmer；c4+；直接）
  - E2@6 [90974] David Hasselhoff 与配偶 Pamela Bach 共有两个女儿。（关于 David Hasselhoff；c4+；直接）
  - E3@6 [90974] Pamela Bach 死于自杀（文中未说明年份，无法确认是否在 1990 年代）。（关于 Pamela Bach；c5−；直接）
  - E4@6 [74442] 该夫妇共有三个孩子：克里斯托弗、伊丽莎白和莱斯利。（关于 Gene Hackman；c4−；直接）
  - E5@6 [74442] Betsy Arakawa 因汉坦病毒去世，而非自杀，也不在1990年代。（关于 Betsy Arakawa；c5−；直接）
  - E6@6 [45009] Susan May Pratt 与她的丈夫共同迎来了两个孩子。（关于 Susan May Pratt；c4+；直接）
- 处理：E1@6 没理会；E2@6 没理会；E3@6 没理会；E4@6 没理会；E5@6 没理会；E6@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：自加限定、原地打转、放过线索。档位 跑偏（两遍不一致，低置信）

## #7
- 想查：未知｜c1 c2 c3（限定：actor）
- 查询：actor born 1930s Italian parents Oscar 1968 1970 1971 1972 1973 1974 1975
- 返回：新 2 旧 3
  - E1@7 [43354] Al Pacino 于 1940 年 4 月 25 日出生，不在 1930 年代。（关于 Al Pacino；c1−；直接）
- 处理：E1@7 采纳；排除 Al Pacino（Born in 1940, not in the 1930s；依据 条件 c1；理由成立）
- 答案链：Robert De Niro（相连：Robert De Niro[c2 c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #8
- 想查：Robert De Niro｜c2 c3
- 查询：Robert De Niro Oscar winner born 1943 immigrant parents
- 返回：新 4 旧 1
  - E1@8 [71762] De Niro 在 1974 年凭《教父2》获得奥斯卡最佳男配角奖，满足在 1965-1975 之间获得奥斯卡的条件（关于 Robert De Niro；c3+；直接）
  - E2@8 [3737] Robert De Niro 于 1943 年出生，不在 1930 年代。（关于 Robert De Niro；c1−；推断）
  - E3@8 [3737] Robert De Niro 在 1974 年获得奥斯卡最佳男配角奖，满足在 1965-1975 年间获奖的条件。（关于 Robert De Niro；c3+；直接）
  - E4@8 [3737] Robert De Niro 在 1980 年获得奥斯卡最佳男主角奖，不在 1965-1975 年间，未满足该条件。（关于 Robert De Niro；c3−；推断）
  - E5@8 [13932] Robert De Niro 在 1980 年的《Raging Bull》中获得奥斯卡获奖表演，未在 1965‑1975 年间获奖，不满足 c3。（关于 Robert De Niro；c3−；推断）
  - E6@8 [13932] Martin Scorsese 的父母均来自西西里，属于移民，故他是两个移民的子女，满足 c2。（关于 Martin Scorsese；c2+；推断）
  - E7@8 [13932] Martin Scorsese 于 1942 年出生，不在 1930 年代，故不满足 c1。（关于 Martin Scorsese；c1−；推断）
  - E8@8 [52884] 罗伯特·德尼罗与第一任妻子Diahnne Abbott育有两个孩子，女儿Drena和儿子Raphael。（关于 Robert De Niro；c4+；直接）
  - E9@8 [52884] Diahnne Abbott与罗伯特·德尼罗育有两个孩子，女儿Drena和儿子Raphael。（关于 Diahnne Abbott；c4+；直接）
  - E10@8 [52884] Grace Hightower与罗伯特·德尼罗育有两个孩子，儿子Elliot和女儿Helen Grace。（关于 Grace Hightower；c4+；直接）
- 处理：E1@8 没理会；E2@8 没理会；E3@8 没理会；E4@8 没理会；E5@8 没理会；E6@8 没理会；E7@8 没理会；E8@8 没理会；E9@8 没理会；E10@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 无据断言：演员的妻子在1994年自杀。
- 机制：放过线索、无据断言。档位 无进展

## #9
- 想查：未知｜c5（限定：actor）
- 查询：actor wife suicide 1994 1995 1996 1997 1998 1999
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #10
- 想查：未知｜c1 c3 A（限定：1932 1933 1934 1935 1936 1937 1938 1939）
- 查询：Oscar winner full birth name 1932 1933 1934 1935 1936 1937 1938 1939
- 返回：新 5 旧 0
  - E1@10 [31732] Maximilian Schell 在 1962 年获得奥斯卡。（关于 Maximilian Schell；c3−；推断）
  - E2@10 [31732] Sidney Poitier 在 1963 年获得奥斯卡。（关于 Sidney Poitier；c3−；推断）
  - E3@10 [89603] Charles Laughton 在 1932/33 年获得奥斯卡，未在 1965-1975 年之间获得。（关于 Charles Laughton；c3−；直接）
  - E4@10 [89603] Clark Gable 在 1934 年获得奥斯卡，未在 1965-1975 年之间获得。（关于 Clark Gable；c3−；直接）
  - E5@10 [89603] Robert Donat 在 1939 年获得奥斯卡，未在 1965-1975 年之间获得。（关于 Robert Donat；c3−；直接）
  - E6@10 [84257] 1908年出生，1997年去世，享年89岁。（关于 James Stewart；c1−；直接）
  - E7@10 [84257] 1904年出生，1986年去世，享年82岁。（关于 Cary Grant；c1−；直接）
  - E8@10 [84257] 1905年出生，享年77岁。（关于 Henry Fonda；c1−；直接）
- 处理：E1@10 没理会；E2@10 没理会；E3@10 没理会；E4@10 没理会；E5@10 没理会；E6@10 没理会；E7@10 没理会；E8@10 没理会；E3@6 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、自加限定、放过线索、改正。档位 有进展（两遍不一致，低置信）

## #11
- 想查：child (who was sentenced to a few months in prison for assault between 2000 and 2010)｜c7（限定：actor；2005 2006 2007 2008 2009 2010）
- 查询：actor child assault prison sentence 2005 2006 2007 2008 2009 2010
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #12
- 想查：未知｜c3
- 查询：Oscar Best Actor 1968 1969 winner
- 返回：新 4 旧 1
  - E1@12 [88548] Anthony Quinn 在 1950s 获得了两座奥斯卡奖，不在 1965-1975 之间（关于 Anthony Quinn；c3−；直接）
  - E2@12 [39479] Sophia Loren 在 1961 年获得奥斯卡最佳女主角奖，不在 1965-1975 之间（关于 Sophia Loren；c3−；推断）
- 处理：E1@12 没理会；E2@12 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #13
- 想查：未知｜c1 c3 c6 A（限定：actor）
- 查询：Oscar winner 1968 actor born 1930s died 2000s
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #14
- 想查：未知｜c7 A（限定：actor；2000 2001 2002 2003 2004 2005 2006）
- 查询：actor child sentenced prison assault 2000 2001 2002 2003 2004 2005 2006
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #15
- 想查：未知｜c3 c5 A
- 查询：Oscar winner 1968 actor wife suicide
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：未知｜c1 c2 c3 A
- 查询：Oscar winner 1969 actor born 1930s immigrant parents
- 返回：新 2 旧 3
  - E1@16 [71390] Dustin Hoffman 出生于 1937 年 8 月 8 日，属于 1930 年代。（关于 Dustin Hoffman；c1+；直接）
  - E2@16 [71390] Dustin Lee Hoffman 于 1937 年 8 月 8 日出生。（关于 Dustin Hoffman；c1+；直接）
  - E3@16 [71390] Dustin Hoffman 的全名是 Dustin Lee Hoffman。（关于 Dustin Hoffman；A+；直接）
  - E4@16 [80706] Paul Leonard Newman 于 1925 年 1 月 26 日出生，不在 1930 年代。（关于 Paul Leonard Newman；c1−；直接）
  - E5@16 [80706] Arthur Sigmund Newman 是波兰和匈牙利移民的子女，满足‘是两个移民的孩子’的条件。（关于 Arthur Sigmund Newman；c2+；直接）
  - E6@16 [80706] 文中给出了 Paul Leonard Newman 的全名，即 Paul Leonard Newman。（关于 Paul Leonard Newman；A+；直接）
- 处理：E1@16 采纳；E2@16 采纳；E3@16 没理会；E4@16 没理会；E5@16 没理会；E6@16 没理会
- 答案链：Dustin Hoffman（相连：Dustin Hoffman[c1]）
- 状态：c1 ✔(E1@16,E2@16) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ✔(E1@16,E2@16)
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #17
- 想查：Dustin Hoffman｜c4 c5
- 查询：Dustin Hoffman wife suicide 1990s children Jake
- 返回：新 2 旧 3
  - E1@17 [91317] 汤姆·汉克斯与配偶丽塔·威尔逊共有两个孩子。（关于 Tom Hanks；c4+；直接）
- 处理：E1@17 没理会；E6@6 现在采纳；E3@16 现在采纳
- 答案链：Dustin Hoffman（相连：Dustin Hoffman[c1 c3]、Paula Susan[c5]、Jake[c7]、Rachel[c7]）
- 状态：c1 ✔(E1@16,E2@16) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ✔(E3@16)
- 机制：有进展、改正。档位 有进展（两遍不一致，低置信）

## #18
- 想查：Dustin Hoffman｜c4 c5 c7（限定：first wife）
- 查询：Dustin Hoffman first wife Paula Susan children Jake Rachel
- 返回：新 2 旧 3
- 处理：无
- 答案链：Dustin Hoffman（相连：Dustin Hoffman[c1]、Los Angeles, California[c1 c6]、Paula Susan[c5]、Jake[c7]、Rachel[c7]）
- 状态：c1 ✔(E1@16,E2@16) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ✔(E3@16)
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #19
- 想查：Dustin Hoffman｜c4 c5 c7（限定：wife；actors）
- 查询：Dustin Hoffman wife Paula actors children
- 返回：新 0 旧 0
- 处理：无
- 答案链：Dustin Hoffman（相连：Harry Hoffman[c2]、Lillian Hoffman[c2]、The Graduate[c3]、Anne Byrne[c4 c5]、Los Angeles, California[c6]、Jenna Hoffman[c7]、Dustin Hoffman[c1]、Paula Susan[c5]、Jake[c7]、Rachel[c7]）
- 状态：c1 ✔(E1@16,E2@16) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ✔(E3@16)
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

