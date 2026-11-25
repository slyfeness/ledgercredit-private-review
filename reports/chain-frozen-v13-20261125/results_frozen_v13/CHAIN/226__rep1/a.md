# 226__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：historical European landmark unveiled early 20th century renovated early 21st century open-air factory
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：open-air factory area[c3]、pizza restaurant[c4]、solicitors office[c4]、fish company[c4]、Asian fusion restaurant[c4]、optician[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled early 20th century renovated early 21st century open-air factory pizza restaurant solicitors fish company Asian fusion restaurant optician
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1910 1920 renovated 2000 2010 open-air factory site
- 返回：新 3 旧 2
  - E1@3 [99861] Liberty Memorial 于 1926 年献堂（dedicated），符合早期 20 世纪揭幕的条件。（关于 Liberty Memorial；c1+；直接）
- 处理：E1@3 没理会
- 答案链：—（相连：historical European landmark (unspecified)[c1 c2 c3 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #4
- 想查：未知｜c1 c2 A
- 查询：monument statue unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 Europe
- 返回：新 5 旧 0
  - E1@4 [44723] 该纪念碑于1900年6月9日揭幕，满足‘在20世纪早期揭幕’的条件。（关于 Civil War Soldiers Monument；c1+；直接）
  - E2@4 [7178] 该纪念碑于1872年4月9日正式揭幕，未在20世纪初揭幕。（关于 Soldiers and Sailors Monument；c1−；直接）
  - E3@4 [28390] 它于1900年7月3日在巴黎的Place d'Iéna揭幕。（关于 Washington (George Washington Monument)；c1+；直接）
  - E4@4 [49628] 布里格姆·杨纪念碑于1893年在芝加哥世博会首次揭幕，不符合早期20世纪揭幕的条件。（关于 Brigham Young Monument；c1−；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E4@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c1 c2 c3 c4 A（限定：2001 2002 2003 2004 2005；statue）
- 查询：European landmark statue renovated 2001 2002 2003 2004 2005 open-air factory location
- 返回：新 4 旧 1
  - E1@5 [42101] 该雕塑在 2008 年完成了清洁修复工作，属于 21 世纪初的翻新。（关于 Kuzgun Acar 的《Abstract Composition (Birds)》雕塑；c2+；直接）
  - E2@5 [42101] 该作品是在约四十年前（约 1980 年）创作并安装的，并非 20 世纪早期揭幕。（关于 Kuzgun Acar 的《Abstract Composition (Birds)》雕塑；c1−；推断）
- 处理：E1@5 没理会；E2@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #6
- 想查：未知｜c1 c2 c3 A
- 查询：European statue monument unveiled 1902 renovated 2002 former factory
- 返回：新 1 旧 4
  - E1@6 [90419] 若标题中的 1900 表示揭幕年份，则该纪念碑满足 c1（在 20 世纪早期揭幕）。（关于 Columbus Monument；c1+；推断）
- 处理：E1@6 没理会
- 答案链：—（相连：open-air factory area[c3]、pizza restaurant[c4]、solicitors office[c4]、fish company[c4]、Asian fusion restaurant[c4]、optician[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：historical European landmark (unspecified)｜c1 c2 c3 c4 A（限定：1902 1903 1904；2002 2003 2004）
- 查询：landmark unveiled 1902 1903 1904 renovated 2002 2003 2004 Europe factory site nearby businesses
- 返回：新 3 旧 2
  - E1@7 [92763] 铁工大楼的原始部分建于上世纪之交，符合早期20世纪揭幕的条件。（关于 The Ironworks Building；c1+；直接）
  - E2@7 [92763] 铁工大楼在2019年重新配置和活化，未在21世纪早期完成翻新，不满足条件c2。（关于 The Ironworks Building；c2−；直接）
- 处理：E1@7 没理会；E2@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：自加限定。档位 跑偏

## #8
- 想查：未知｜c1 c2 c3 c4 A（限定：Belgium France Netherlands Germany）
- 查询：monument unveiled 1902 1903 1904 1905 Belgium France Netherlands Germany renovated 2002 2003 2004 2005
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #9
- 想查：未知｜c1 c2 c3 c4 A
- 查询：landmark unveiled 1902 renovated 2002 open-air factory site European city nearby businesses
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜c1 c2 c3 c4 A
- 查询：statue monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 Europe factory
- 返回：新 1 旧 4
  - E1@10 [57220] Charcot雕像于 1898 年竖立，属于 19 世纪末，而非 20 世纪早期。（关于 Charcot雕像；c1−；直接）
  - E2@10 [57220] 文中未提及Charcot雕像在 21 世纪初进行过翻修。（关于 Charcot雕像；c2−；推断）
- 处理：E1@10 没理会；E2@10 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #11
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European landmark unveiled 1902 renovated 2002 open-air factory nearby pizza solicitors fish Asian optician
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：未知｜c1 c2 c3 c4 A
- 查询：unveiled 1902 statue monument Europe renovated 2002
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜c1 c2 c3 A
- 查询：European monument unveiled 1902 renovated 2002 former factory site
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

## #14
- 想查：未知｜c1 c2 A
- 查询：European monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010
- 返回：新 1 旧 4
  - E1@14 [718] 该纪念碑于1902年5月15日公开落成，属于20世纪早期揭幕。（关于 Soldiers' and Sailors' Monument (Indianapolis)；c1+；直接）
- 处理：E1@14 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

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
- 想查：未知｜c1 c2 c3 c4 A（限定：1902；2002 2003 2004 2005）
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 former factory site nearby businesses
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：pizza restaurant[c4]、solicitors office[c4]、fish company[c4]、Asian fusion restaurant[c4]、optician[c4]、open-air factory site[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #18
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904 1905 1906 1907 1908 1909 1910；2002 2003 2004 2005 2006 2007 2008 2009 2010）
- 查询：monument unveiled 1902 1903 1904 1905 1906 Europe renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 factory site
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #19
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 former open-air factory
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展

