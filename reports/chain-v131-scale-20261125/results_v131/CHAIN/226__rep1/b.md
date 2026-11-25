# 226__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：historical European landmark unveiled early 20th century renovated early 21st century open-air factory
- 返回：新 5 旧 0
  - E1@1 [11291] Julia Stoschek Foundation 的杜塞尔多夫总部在 21 世纪初（2010 年左右）开始进行结构性翻修。（关于 Julia Stoschek Foundation；c2+；直接）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled early 20th century renovated early 21st century open-air factory pizza restaurant solicitors fish company Asian fusion restaurant optician
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 A（限定：1910 1920；2000 2010）
- 查询：European monument unveiled 1910 1920 renovated 2000 2010 open-air factory site
- 返回：新 3 旧 2
  - E1@3 [99861] Liberty Memorial 于 1926 年落成并献献，未在 1910‑1920 年间揭幕。（关于 Liberty Memorial；c1−；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1 c2 A
- 查询：monument statue unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 Europe
- 返回：新 5 旧 0
  - E1@4 [44723] 该纪念碑于1900年6月9日揭幕，符合“20世纪早期揭幕”的条件。（关于 Civil War Soldiers Monument；c1+；直接）
  - E2@4 [7178] 该纪念碑于1872年揭幕，不符合‘20世纪初揭幕’的条件。（关于 Soldiers and Sailors Monument；c1−；直接）
  - E3@4 [28390] 它于1900年7月3日在巴黎的伊耶纳广场揭幕。（关于 Washington (George Washington Monument)；c1+；直接）
  - E4@4 [49628] 布里格姆·杨纪念碑于1893年在芝加哥世博会首次揭幕，未在20世纪早期揭幕。（关于 Brigham Young Monument；c1−；推断）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E4@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c1 c2 c3 c4 A（限定：statue）
- 查询：European landmark statue renovated 2001 2002 2003 2004 2005 open-air factory location
- 返回：新 4 旧 1
  - E1@5 [42101] 该雕塑在 2008 年完成了清洁修复项目，属于 21 世纪初的翻新。（关于 Kuzgun Acar 的《Abstract Composition ("Birds")》雕塑；c2+；直接）
  - E2@5 [42101] 该雕塑在 2013 年重新启动修复工作，属于 21 世纪初的翻新。（关于 Kuzgun Acar 的《Abstract Composition ("Birds")》雕塑；c2+；直接）
  - E3@5 [24200] 这些雕像在16世纪初被委托制作，显然不是在20世纪初揭幕的。（关于 Schwarze Mander（28座文艺复兴时期的青铜雕像）；c1−；直接）
- 处理：E1@5 没理会；E2@5 没理会；E3@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：1902 年揭幕。
- 机制：原地打转、自加限定、放过线索、无据断言。档位 跑偏

## #6
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European statue monument unveiled 1902 renovated 2002 former factory
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904；2002 2003 2004）
- 查询：landmark unveiled 1902 1903 1904 renovated 2002 2003 2004 Europe factory site nearby businesses
- 返回：新 3 旧 2
  - E1@7 [92763] The original section of the Ironworks building was erected around the turn of the last century。（关于 The Ironworks Building；c1+；推断）
  - E2@7 [92763] In 2019 we reconfigured and revitalized the building。（关于 The Ironworks Building；c2−；直接）
- 处理：E1@7 没理会；E2@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #8
- 想查：未知｜c1 c2 c3 c4 A
- 查询：monument unveiled 1902 1903 1904 1905 Belgium France Netherlands Germany renovated 2002 2003 2004 2005
- 返回：新 3 旧 2
  - E1@8 [51067] 该纪念碑建于1961年，不符合20世纪早期揭幕的条件。（关于 Monument to Heroes of the National Liberation Movement；c1−；直接）
- 处理：E1@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled 1902 renovated 2002 open-air factory site European city nearby businesses
- 返回：新 2 旧 3
  - E1@9 [40027] El Ateneo Grand Splendid 的建筑始建于 1919 年，属于 20 世纪早期。（关于 El Ateneo Grand Splendid；c1+；推断）
  - E2@9 [40027] El Ateneo Grand Splendid 于 2000 年改建为书店，属于 21 世纪早期的翻新。（关于 El Ateneo Grand Splendid；c2+；推断）
- 处理：E1@9 没理会；E2@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #10
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904 1905；2002 2003 2004 2005 2006 2007）
- 查询：statue monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 Europe factory
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：open-air factory[c3]、pizza restaurant[c4]、solicitors office[c4]、fish company[c4]、Asian fusion restaurant[c4]、optician[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #11
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European landmark unveiled 1902 renovated 2002 open-air factory nearby pizza solicitors fish Asian optician
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：未知｜c1 c2
- 查询：unveiled 1902 statue monument Europe renovated 2002
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 renovated 2002 former factory site
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #14
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：historical European landmark (unspecified)[c1 c2 c3 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #15
- 想查：未知｜c1 c2 c3 c4 A（限定：1902；Belgium France Germany Netherlands）
- 查询：monument unveiled 1902 Belgium France Germany Netherlands open-air factory nearby businesses
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #16
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled 1902 renovated 2002 Europe former factory site nearby businesses pizza solicitors fish Asian optician
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 former factory site nearby businesses
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：未知｜c1 c2 c3 c4 A
- 查询：monument unveiled 1902 1903 1904 1905 1906 Europe renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 factory site
- 返回：新 0 旧 5
- 处理：排除 pizza restaurant（It is a nearby business, not the historical landmark.；依据 无依据；理由成立）；排除 solicitors office（It is a nearby business, not the historical landmark.；依据 条件 c4；理由成立）；排除 fish company（It is a nearby business, not the historical landmark.；依据 条件 c4；理由成立）；排除 Asian fusion restaurant（It is a nearby business, not the historical landmark.；依据 条件 c4；理由成立）；排除 optician（It is a nearby business, not the historical landmark.；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #19
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 former open-air factory
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

