# 226__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：historical European landmark unveiled early 20th century renovated early 21st century open-air factory
- 返回：新 5 旧 0
  - E1@1 [11291] 该建筑原建于1907年，属于20世纪早期揭幕。（关于 Julia Stoschek Foundation；c1+；直接）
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
- 无据断言：欧洲纪念碑于1920年揭幕
- 机制：原地打转、无据断言。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1910 1920 renovated 2000 2010 open-air factory site
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：该地标于1902年揭幕。；该地标于1903年揭幕。；该地标于2002年翻新。；该地标于2003年翻新。；该地标于2004年翻新。
- 机制：原地打转、无据断言。档位 无进展（两遍不一致，低置信）

## #4
- 想查：未知｜c1 c2 A
- 查询：monument statue unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 Europe
- 返回：新 5 旧 0
  - E1@4 [7178] 该纪念碑于 1872 年 4 月 9 日揭幕，未在 20 世纪初揭幕。（关于 Soldiers and Sailors Monument；c1−；推断）
  - E2@4 [28390] 该纪念碑于1900年7月3日在巴黎的伊纳广场揭幕，符合“20世纪早期揭幕”的条件。（关于 Washington (George Washington Monument)；c1+；直接）
  - E3@4 [49628] 它最初于 1893 年在芝加哥世博会揭幕。（关于 Brigham Young Monument；c1−；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #5
- 想查：未知｜c1 c2 c3 c4 A（限定：2001 2002 2003 2004 2005；statue）
- 查询：European landmark statue renovated 2001 2002 2003 2004 2005 open-air factory location
- 返回：新 4 旧 1
  - E1@5 [42101] 在 2008 年，CAF 完成了对伊斯坦布尔 Manifaturacılar Bazaar 的艺术作品的清洁项目，属于对该雕塑的翻新。（关于 《ABSTRACT COMPOSITION ("BIRDS")》雕塑；c2+；直接）
  - E2@5 [42101] 2013 年项目组重新启动了未完成的工作，继续对该雕塑进行修复，属于对该雕塑的翻新。（关于 《ABSTRACT COMPOSITION ("BIRDS")》雕塑；c2+；直接）
- 处理：E1@5 没理会；E2@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏（两遍不一致，低置信）

## #6
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European statue monument unveiled 1902 renovated 2002 former factory
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled 1902 1903 1904 renovated 2002 2003 2004 Europe factory site nearby businesses
- 返回：新 3 旧 2
  - E1@7 [92763] The Ironworks Building 建于 20 世纪初（约在上世纪之交）。（关于 The Ironworks Building；c1+；直接）
  - E2@7 [92763] The Ironworks Building 于 2019 年重新改造和翻新，未在 21 世纪早期完成翻新。（关于 The Ironworks Building；c2−；推断）
- 处理：E1@7 没理会；E2@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #8
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904 1905；2002 2003 2004 2005；Belgium France Netherlands Germany）
- 查询：monument unveiled 1902 1903 1904 1905 Belgium France Netherlands Germany renovated 2002 2003 2004 2005
- 返回：新 3 旧 2
  - E1@8 [51067] 该纪念碑建于 1961 年，未在 20 世纪早期揭幕。（关于 Monument to Heroes of the National Liberation Movement（位于阿德姆·贾沙里广场的纪念碑）；c1−；直接）
  - E2@8 [51067] 该纪念碑的翻新项目在 2015 年宣布，未在 2000–2005 年间进行。（关于 Monument to Heroes of the National Liberation Movement（位于阿德姆·贾沙里广场的纪念碑）；c2−；直接）
- 处理：E1@8 没理会；E2@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #9
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled 1902 renovated 2002 open-air factory site European city nearby businesses
- 返回：新 2 旧 3
  - E1@9 [40027] 2005 年的计划表明该地标在 21 世纪初进行了翻修。（关于 Boekhandel Dominicanen；c2+；推断）
  - E2@9 [40027] 该建筑的历史可追溯到 1919 年，属于 20 世纪早期。（关于 El Ateneo Grand Splendid；c1+；直接）
- 处理：E1@9 没理会；E2@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #10
- 想查：未知｜c1 c2 c3 c4 A
- 查询：statue monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 Europe factory
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #11
- 想查：未知｜c1 c2 c3 c4 A（限定：1902；2002）
- 查询：European landmark unveiled 1902 renovated 2002 open-air factory nearby pizza solicitors fish Asian optician
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #12
- 想查：未知｜c1 c2 c3 c4 A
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
- 处理：E1@5 现在采纳；E1@9 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、改正。档位 有进展（两遍不一致，低置信）

## #14
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904 1905 2002 2003 2004 2005 2006 2007 2008 2009 2010）
- 查询：European monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010
- 返回：新 1 旧 4
  - E1@14 [718] 该纪念碑于 1902 年 5 月 15 日公开落成，符合早期 20 世纪揭幕的条件。（关于 Soldiers' and Sailors' Monument (Indianapolis)；c1+；直接）
- 处理：E1@14 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏（两遍不一致，低置信）

## #15
- 想查：未知｜c1 c3 c4 A（限定：1902；Belgium France Germany Netherlands）
- 查询：monument unveiled 1902 Belgium France Germany Netherlands open-air factory nearby businesses
- 返回：新 2 旧 3
  - E1@15 [56318] 该展览于 1900 年举办，符合“20 世纪早期揭幕”的条件。（关于 Exposition Universelle (1900)；c1+；直接）
- 处理：E1@15 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #16
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled 1902 renovated 2002 Europe former factory site nearby businesses pizza solicitors fish Asian optician
- 返回：新 3 旧 2
- 处理：E1@14 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、改正。档位 有进展（两遍不一致，低置信）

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
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #19
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 former open-air factory
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

