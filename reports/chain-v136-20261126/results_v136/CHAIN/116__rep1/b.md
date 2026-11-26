# 116__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：Oscar winner 1965-1975 born 1930s immigrant parents spouse suicide 1990s child prison assault
  - 拿到 E1@1 [35634] Al Pacino 于 1940 年出生，不在 1930 年代。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E2@1 [35634] 文中只提到 Pacino 获得了奥斯卡提名，而没有获奖，说明他未在 1965–1975 年间获得奥斯卡。（关于 Al Pacino；c2−；推断） ✓
  - 拿到 E3@1 [34118] Al Pacino 于 1940 年 4 月 25 日出生，不在 1930 年代。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E4@1 [34118] Al Pacino 只获得了 1972 年《教父》中的提名，未在 1965–1975 年间获奥斯卡奖。（关于 Al Pacino；c2−；直接） ✓
  - 拿到 E5@1 [18111] Al Pacino 于 1940 年出生，不在 1930 年代出生。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E6@1 [18111] Al Pacino 只获得了奥斯卡提名，没有在 1965–1975 年间获奖。（关于 Al Pacino；c2−；直接） ✓
  - 拿到 E7@1 [44833] Gene Hackman 于 1930 年 1 月 30 日出生，属于 1930 年代出生。（关于 Gene Hackman；c1+；直接）
  - 拿到 E8@1 [44833] Gene Hackman 在 1972 年凭《The French Connection》获得奥斯卡最佳男主角奖，符合 1965–1975 年间获奖的条件。（关于 Gene Hackman；c2+；直接）
  - 拿到 E9@1 [44833] Gene Hackman 死于新墨西哥州圣菲市，而出生于加利福尼亚州圣贝纳迪诺市，未在出生城市去世。（关于 Gene Hackman；c4−；推断）
  - 拿到 E10@1 [54176] Al Pacino 于 1940 年出生，不在 1930 年代。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E11@1 [54176] Al Pacino 只获得提名，没有在 1965–1975 年间获奖。（关于 Al Pacino；c2−；直接） ✓
- 候选线：—；放弃 Al Pacino（Born in 1940 (not the 1930s) and lacks evidence of a spouse who committed suicide in the 1990s or a child sentenced to prison.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、放过线索

## #2
- 追：未知｜c2 c3 c5 A（限定：celebrity）
- 查询：celebrity spouse suicide 1990s child prison assault Oscar winner
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #3
- 追：未知｜c3 c5 A
- 查询：actor wife suicide 1990s child prison sentence assault
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：Oscar winner 1965 1970 1975 immigrant parents wife suicide 1990s died 2000s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #5
- 追：未知｜c5 A（限定：actor）
- 查询：actor child sentenced prison assault 2000 2010
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #6
- 追：未知｜c3
- 查询：actor wife suicide 1990s two children
  - 拿到 E1@6 [90974] David Hasselhoff 的配偶 Pamela Bach 于 2025 年自杀，不符合 1990 年代自杀的条件。（关于 David Hasselhoff；c3−；直接）
  - 拿到 E2@6 [74442] Gene Hackman 与第一任妻子 Faye Maltese 共有三名子女，而条件要求恰好两名子女。（关于 Gene Hackman；c3−；直接）
  - 拿到 E3@6 [74442] Gene Hackman 的第二任妻子 Betsy Arakawa 因 hantavirus 去世，并非自杀。（关于 Gene Hackman；c3−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #7
- 追：未知｜c1 c2
- 查询：actor born 1930s Italian parents Oscar 1968 1970 1971 1972 1973 1974 1975
  - 拿到 E1@7 [43354] Al Pacino 于 1940 年 4 月 25 日出生，不在 1930 年代。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E2@7 [43354] 文中只提到 Pacino 获得了奥斯卡提名，而未获奖，说明他未在 1965‑1975 年间获得奥斯卡。（关于 Al Pacino；c2−；推断） ✓
- 候选线：Robert De Niro（相连：Oscar (Academy Award)[c2]、born in the 1930s to two immigrant parents[c1]）；放弃 Al Pacino（Born in 1940, not in the 1930s, so fails condition c1.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #8
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：Robert De Niro Oscar winner born 1943 immigrant parents
  - 拿到 E1@8 [71762] 罗伯特·德尼罗在 1974 年获得了奥斯卡最佳男配角奖，满足在 1965–1975 年间获得奥斯卡的条件。（关于 Robert De Niro；c2+；直接）
  - 拿到 E2@8 [3737] 罗伯特·德尼罗在 1974 年凭《教父2》获得了奥斯卡最佳男配角奖，满足条件 c2。（关于 Robert De Niro；c2+；直接）
  - 拿到 E3@8 [13932] Martin Scorsese 于 1942 年出生，不在 1930 年代。（关于 Martin Scorsese；c1−；直接）
  - 拿到 E4@8 [13932] Scorsese 所导演的获奥斯卡表演出现在 1980 年，而不是 1965‑1975 年之间。（关于 Martin Scorsese；c2−；直接）
  - 拿到 E5@8 [52884] Robert De Niro 是奥斯卡得主（获奖时间在 1965‑1975 之间）（关于 Robert De Niro；c2+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索（诊断：无据断言）

## #9
- 追：未知｜c3（限定：1994 1995 1996 1997 1998 1999）
- 查询：actor wife suicide 1994 1995 1996 1997 1998 1999
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #10
- 追：未知｜c1 c2 A
- 查询：Oscar winner full birth name 1932 1933 1934 1935 1936 1937 1938 1939
  - 拿到 E1@10 [4241] Luise Rainer 于 1910 年 1 月 12 日出生，不在 1930 年代。（关于 Luise Rainer；c1−；直接）
  - 拿到 E2@10 [4241] Luise Rainer 在 1937 年和 1938 年获得奥斯卡奖，不在 1965–1975 年间。（关于 Luise Rainer；c2−；直接）
  - 拿到 E3@10 [4241] Luise Rainer 于 2014 年去世，不在 2000 年代。（关于 Luise Rainer；c4−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #11
- 追：未知｜c5
- 查询：actor child assault prison sentence 2005 2006 2007 2008 2009 2010
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #12
- 追：未知｜c2
- 查询：Oscar Best Actor 1968 1969 winner
  - 拿到 E1@12 [39479] 她在 1961 年因《Two Women》获得奥斯卡最佳女主角奖，未在 1965‑1975 年间获奖。（关于 Sophia Loren；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #13
- 追：未知｜c1 c2 c4 A（限定：1968）
- 查询：Oscar winner 1968 actor born 1930s died 2000s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #14
- 追：未知｜c5（限定：actor）
- 查询：actor child sentenced prison assault 2000 2001 2002 2003 2004 2005 2006
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #15
- 追：未知｜c2 c3 A（限定：wife）
- 查询：Oscar winner 1968 actor wife suicide
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #16
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：Oscar winner 1969 actor born 1930s immigrant parents
  - 拿到 E1@16 [71390] Dustin Hoffman 的两座奥斯卡分别在 1979 年和 1988 年获得，未在 1965–1975 年间获奖。（关于 Dustin Hoffman；c2−；直接） ✓
  - 拿到 E2@16 [80706] Paul Newman 于 1925 年出生，且父母是移民，但出生年份不在 1930 年代。（关于 Paul Newman；c1−；直接）
- 候选线：Dustin Hoffman（相连：Dustin Hoffman[c1]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #17
- 追：Dustin Hoffman｜c3（限定：wife）
- 查询：Dustin Hoffman wife suicide 1990s children Jake
- 候选线：Dustin Hoffman（相连：Dustin Hoffman[c1 c2 c3 c4 c5]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：自加限定、知错不改（诊断：冲突不改）

## #18
- 追：Dustin Hoffman｜c3 c5 A（限定：first wife）
- 查询：Dustin Hoffman first wife Paula Susan children Jake Rachel
- 候选线：Dustin Hoffman（相连：Los Angeles, California[c1 c4]、Paula (first wife)[c3]、children (including Jake)[c3 c5]、Dustin Hoffman[c1 c2 c3 c4 c5]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定、知错不改（诊断：冲突不改）

## #19
- 追：Dustin Hoffman｜c3
- 查询：Dustin Hoffman wife Paula actors children
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

