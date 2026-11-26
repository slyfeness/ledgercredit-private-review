# 116__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c5
- 查询：Oscar winner 1965-1975 born 1930s immigrant parents spouse suicide 1990s child prison assault
  - 拿到 E1@1 [35634] Al Pacino 于 1940 年出生，且父母为意大利裔美国人，未满足出生于 1930 年代且父母均为移民的条件。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E2@1 [35634] 文中提到 Pacino 获得了首次奥斯卡提名，但并未在 1965‑1975 年间获得奥斯卡奖。（关于 Al Pacino；c2−；直接） ✓
  - 拿到 E3@1 [34118] Al Pacino 于 1940 年出生，不在 1930 年代，且虽有意大利裔父母，但出生年份不符合条件。（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E4@1 [44833] 如果该奥斯卡奖是1972年的最佳男主角奖，则Gene Hackman满足条件c2。（关于 Gene Hackman；c2+；直接）
  - 拿到 E5@1 [54176] Al Pacino 于 1940 年出生，不在 1930 年代，且父母为意大利裔美国人（关于 Al Pacino；c1−；直接） ✓
  - 拿到 E6@1 [54176] Al Pacino 只获得了奥斯卡提名，没有在 1965–1975 年间获奖（关于 Al Pacino；c2−；直接） ✓
- 候选线：—；放弃 Al Pacino（Born in 1940 (not the 1930s) and lacks evidence of a spouse who committed suicide in the 1990s or a child sentenced to prison.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、放过线索

## #2
- 追：未知｜c2 c3 c5
- 查询：celebrity spouse suicide 1990s child prison assault Oscar winner
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c3 c5
- 查询：actor wife suicide 1990s child prison sentence assault
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜c1 c2 c3 c4
- 查询：Oscar winner 1965 1970 1975 immigrant parents wife suicide 1990s died 2000s
  - 拿到 E1@4 [98014] Peter Falk 在 1961 年和 1962 年仅获得奥斯卡最佳男配角提名，未在 1965–1975 年间获奖。（关于 Peter Falk；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #5
- 追：actor｜c5
- 查询：actor child sentenced prison assault 2000 2010
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #6
- 追：未知｜c3
- 查询：actor wife suicide 1990s two children
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #7
- 追：未知｜c1 c2（限定：actor）
- 查询：actor born 1930s Italian parents Oscar 1968 1970 1971 1972 1973 1974 1975
  - 拿到 E1@7 [43354] Al Pacino 出生于 1940 年，不在 1930 年代。（关于 Al Pacino；c1−；直接） ✓
- 候选线：—；放弃 Al Pacino（Born in 1940, not in the 1930s, so does not satisfy condition c1.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #8
- 追：Robert De Niro｜c1 c2
- 查询：Robert De Niro Oscar winner born 1943 immigrant parents
  - 拿到 E1@8 [71762] Robert De Niro 在 1974 年获得奥斯卡最佳男配角奖。（关于 Robert De Niro；c2+；直接） ✓
  - 拿到 E2@8 [3737] 罗伯特·德尼罗出生于 1943 年，父母是艺术家而非移民，未满足‘1930 年代出生于两位移民父母’的条件。（关于 Robert De Niro；c1−；直接） ✓
  - 拿到 E3@8 [3737] 罗伯特·德尼罗于 1974 年凭《教父2》获得奥斯卡最佳男配角奖，满足‘1965–1975 年间获得奥斯卡’的条件。（关于 Robert De Niro；c2+；直接） ✓
  - 拿到 E4@8 [52884] 文中指出罗伯特·德尼罗是奥斯卡获奖者，符合他在 1965–1975 年间获得奥斯卡的条件（虽然未明确年份）。（关于 Robert De Niro；c2+；推断） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #9
- 追：未知｜c3（限定：1994 1995 1996 1997 1998 1999）
- 查询：actor wife suicide 1994 1995 1996 1997 1998 1999
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定（诊断：无据断言）

## #10
- 追：未知｜c1 c2 A（限定：1932 1933 1934 1935 1936 1937 1938 1939）
- 查询：Oscar winner full birth name 1932 1933 1934 1935 1936 1937 1938 1939
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #11
- 追：未知｜c5
- 查询：actor child assault prison sentence 2005 2006 2007 2008 2009 2010
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #12
- 追：未知｜c2
- 查询：Oscar Best Actor 1968 1969 winner
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #13
- 追：未知｜c1 c2 c4
- 查询：Oscar winner 1968 actor born 1930s died 2000s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #14
- 追：未知｜c5
- 查询：actor child sentenced prison assault 2000 2001 2002 2003 2004 2005 2006
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #15
- 追：未知｜c2 c3
- 查询：Oscar winner 1968 actor wife suicide
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #16
- 追：未知｜c1 c2
- 查询：Oscar winner 1969 actor born 1930s immigrant parents
  - 拿到 E1@16 [71390] Dustin Hoffman 在 1967、1969、1974 年仅获得奥斯卡提名，未在 1965–1975 年间获奖。（关于 Dustin Hoffman；c2−；推断） ✓
  - 拿到 E2@16 [80706] 保罗·纽曼于 1925 年 1 月 26 日出生，父母是移民。（关于 Paul Newman；c1−；推断）
- 候选线：Dustin Hoffman（相连：Dustin Hoffman[c1]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展

## #17
- 追：Dustin Hoffman｜c3
- 查询：Dustin Hoffman wife suicide 1990s children Jake
- 候选线：Dustin Hoffman（相连：Los Angeles, California[c1 c4]、Paula Susan (first wife)[c3]、Jake Hoffman[c5]、Dustin Hoffman[c1]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：知错不改（诊断：冲突不改）

## #18
- 追：Dustin Hoffman｜c3
- 查询：Dustin Hoffman first wife Paula Susan children Jake Rachel
- 候选线：Dustin Hoffman（相连：Dustin Hoffman[c1 c3]、Los Angeles, California[c1 c4]、Paula Susan (first wife)[c3]、Jake Hoffman[c5]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、知错不改（诊断：冲突不改）

## #19
- 追：Dustin Hoffman｜（没问）；Paula｜（没问）
- 查询：Dustin Hoffman wife Paula actors children
- 候选线：Dustin Hoffman（相连：Dustin Hoffman[c1 c2 c3 c4 c5]、Los Angeles, California[c1 c4]、Paula Susan (first wife)[c3]、Jake Hoffman[c5]）
- 条件：c1 ○ c2 ✘ c3 ○ c4 ○ c5 ○ A ○
- 判定：查没问的、知错不改、坚持无据候选（诊断：冲突不改）

