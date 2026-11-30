# 226__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：historical European landmark unveiled early 20th century renovated early 21st century open-air factory
- 返回：新 5 旧 0
  - E1@1 [55012] Völklingen Ironworks 是 UNESCO 世界遗产，属于历史性欧洲地标。（关于 Völklingen Ironworks；c1+；推断）
  - E2@1 [11726] 该雕像于1871年（约）揭幕，不满足早期20世纪揭幕的条件（关于 约翰·科克里尔的雕像；c2−；推断）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c2 c3 c4 c5 A
- 查询：landmark unveiled early 20th century renovated early 21st century open-air factory pizza restaurant solicitors fish company Asian fusion restaurant optician
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：European monument[c2 c3 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c2 c3 c4 A（限定：1910 1920；2000 2010）
- 查询：European monument unveiled 1910 1920 renovated 2000 2010 open-air factory site
- 返回：新 3 旧 2
  - E1@3 [19567] Centennial Hall 于 1913 年 5 月开放，属于 20 世纪早期，满足 c2 条件。（关于 Centennial Hall；c2+；直接）
  - E2@3 [19567] 该建筑于 1904 年和 1911 年分两期建成，属于 20 世纪早期，满足 c2 条件。（关于 前艺术与应用艺术学院的建筑（魏玛）；c2+；推断）
  - E3@3 [19567] Tuschkastensiedlung Falkenberg 的建造时间为 1913-1916，属于 20 世纪早期，满足 c2 条件。（关于 Tuschkastensiedlung Falkenberg；c2+；推断）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 A（限定：1902 1903 1904 1905；2002 2003 2004 2005）
- 查询：monument statue unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 Europe
- 返回：新 5 旧 0
  - E1@4 [44723] 该纪念碑于1900年6月9日揭幕。（关于 Civil War Soldiers Monument；c2+；直接）
  - E2@4 [7178] 士兵与水手纪念碑于1872年4月9日揭幕，不在20世纪早期。（关于 Soldiers and Sailors Monument；c2−；推断）
  - E3@4 [7178] 士兵与水手纪念碑位于美国底特律，不是欧洲的历史地标。（关于 Soldiers and Sailors Monument；c1−；推断）
  - E4@4 [28390] 它位于巴黎，属于欧洲的历史性地标。（关于 Washington (George Washington Monument)；c1+；推断）
  - E5@4 [28390] 它于1900年7月3日在巴黎的Place d'Iéna揭幕。（关于 Washington (George Washington Monument)；c2+；直接）
  - E6@4 [49628] 它最初于 1893 年在芝加哥世博会上揭幕。（关于 The Brigham Young Monument；c2−；直接）
  - E7@4 [49628] 它被搬到了美国盐湖城。（关于 The Brigham Young Monument；c1−；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E4@4 没理会；E5@4 没理会；E6@4 没理会；E7@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏（两遍不一致，低置信）

## #5
- 想查：未知｜c1 c3 c4 A（限定：statue；2001 2002 2003 2004 2005）
- 查询：European landmark statue renovated 2001 2002 2003 2004 2005 open-air factory location
- 返回：新 4 旧 1
  - E1@5 [35827] 该青铜雕像于1976年被列为遗产，满足历史欧洲地标的条件。（关于 the bronze bust of Schuman；c1+；直接）
  - E2@5 [15276] Statue of Unity 位于印度古吉拉特邦，未满足历史欧洲地标的条件。（关于 Statue of Unity；c1−；推断）
  - E3@5 [42101] 该雕塑在2008年完成了清洁修复，但2008年不属于早期21世纪（约2000‑2005），因此不满足c3。（关于 Abstract Composition (Birds) 雕塑；c3−；推断）
  - E4@5 [42101] 该雕塑在2013年重新启动修复工作，亦不属于早期21世纪（约2000‑2005），因此不满足c3。（关于 Abstract Composition (Birds) 雕塑；c3−；推断）
- 处理：E1@5 没理会；E2@5 没理会；E3@5 没理会；E4@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #6
- 想查：未知｜c1 c2 c3 c4 A（限定：1902；2002）
- 查询：European statue monument unveiled 1902 renovated 2002 former factory
- 返回：新 1 旧 4
- 处理：E2@3 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展（两遍不一致，低置信）

## #7
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：1902 1903 1904；2002 2003 2004）
- 查询：landmark unveiled 1902 1903 1904 renovated 2002 2003 2004 Europe factory site nearby businesses
- 返回：新 3 旧 2
  - E1@7 [56942] Eiffel Tower 于 1889 年建成，不符合早期 20 世纪揭幕的条件。（关于 Eiffel Tower；c2−；推断）
  - E2@7 [56942] Leaning Tower of Pisa 于 1372 年完工，不符合早期 20 世纪揭幕的条件。（关于 Leaning Tower of Pisa；c2−；推断）
  - E3@7 [56942] Neuschwanstein Castle 于 1886 年完工，不符合早期 20 世纪揭幕的条件。（关于 Neuschwanstein Castle；c2−；推断）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #8
- 想查：未知｜c1 c2 c3 A（限定：1902 1903 1904 1905；2002 2003 2004 2005；Belgium France Netherlands Germany）
- 查询：monument unveiled 1902 1903 1904 1905 Belgium France Netherlands Germany renovated 2002 2003 2004 2005
- 返回：新 3 旧 2
  - E1@8 [66183] World War I Montsec American Monument 是位于法国的历史性欧洲地标。（关于 World War I Montsec American Monument；c1+；推断）
- 处理：E1@8 没理会
- 答案链：—（相连：pizza restaurant[c5]、solicitors office[c5]、fish company[c5]、Asian fusion restaurant[c5]、optician[c5]、open-air factory[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #9
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：1902 2002）
- 查询：landmark unveiled 1902 renovated 2002 open-air factory site European city nearby businesses
- 返回：新 2 旧 3
  - E1@9 [40027] Boekhandel Dominicanen 原建于13世纪的多米尼加教堂，位于荷兰马斯特里赫特，属于欧洲历史地标，满足c1。（关于 Boekhandel Dominicanen；c1+；推断）
  - E2@9 [40027] 2005 年制定恢复计划并对原有彩绘玻璃、拱顶、壁画等进行修复，表明该地标在21世纪初完成翻新，满足c3。（关于 Boekhandel Dominicanen；c3+；推断）
  - E3@9 [40027] El Ateneo Grand Splendid 的建筑始建于1919年，属于20世纪早期，满足c2。（关于 El Ateneo Grand Splendid；c2+；推断）
  - E4@9 [83276] Zogu Bridge 是历史性的欧洲地标。（关于 Zogu Bridge；c1+；推断）
  - E5@9 [83276] Récollets Convent 是历史性的欧洲地标。（关于 Récollets Convent；c1+；推断）
  - E6@9 [83276] Doel Village and Cultural Landscape 是历史性的欧洲地标。（关于 Doel Village and Cultural Landscape；c1+；推断）
- 处理：E1@9 没理会；E2@9 采纳；E3@9 没理会；E4@9 没理会；E5@9 没理会；E6@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：2003年；2004年
- 机制：有进展、自加限定、放过线索、无据断言。档位 有进展（两遍不一致，低置信）

## #10
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904 1905；2002 2003 2004 2005 2006 2007）
- 查询：statue monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 Europe factory
- 返回：新 1 旧 4
  - E1@10 [57220] 该雕像于 1898 年揭幕，不符合早期 20 世纪（1902-1905）揭幕的条件。（关于 Charcot的雕像；c2−；推断）
- 处理：E1@10 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #11
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：1902 2002）
- 查询：European landmark unveiled 1902 renovated 2002 open-air factory nearby pizza solicitors fish Asian optician
- 返回：新 4 旧 1
  - E1@11 [15006] 埃菲尔铁塔是历史性的欧洲地标。（关于 Eiffel Tower；c1+；推断）
  - E2@11 [15006] 皇家阿尔伯特音乐厅是历史性的欧洲地标。（关于 Royal Albert Hall；c1+；推断）
  - E3@11 [15006] 科隆大教堂是历史性的欧洲地标。（关于 Cologne Cathedral；c1+；推断）
  - E4@11 [65134] Eiffel Tower 于 1889 年建成，未在 20 世纪早期揭幕，不符合条件 c2。（关于 Eiffel Tower；c2−；推断）
  - E5@11 [70075] The Colosseum 是古代圆形剧场，属于历史性的欧洲地标。（关于 The Colosseum；c1+；推断）
- 处理：E1@11 没理会；E2@11 没理会；E3@11 没理会；E4@11 没理会；E5@11 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #12
- 想查：未知｜c2 c3（限定：1902 2002；statue monument）
- 查询：unveiled 1902 statue monument Europe renovated 2002
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #13
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 2002）
- 查询：European monument unveiled 1902 renovated 2002 former factory site
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #14
- 想查：未知｜c1 c2 c3 A（限定：1902 1903 1904 1905；2002 2003 2004 2005 2006 2007 2008 2009 2010）
- 查询：European monument unveiled 1902 1903 1904 1905 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010
- 返回：新 1 旧 4
  - E1@14 [718] 该纪念碑于1902年5月15日公开献献，符合早期20世纪揭幕的条件。（关于 Soldiers' and Sailors' Monument (Indianapolis)；c2+；直接）
  - E2@14 [718] 该纪念碑位于美国印第安纳州印第安纳波利斯，非欧洲地区，故不符合历史欧洲地标的条件。（关于 Soldiers' and Sailors' Monument (Indianapolis)；c1−；推断）
- 处理：E1@14 采纳；E2@14 没理会；E1@8 现在采纳；E1@9 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、自加限定、放过线索、改正。档位 有进展（两遍不一致，低置信）

## #15
- 想查：未知｜c1 c2 c4 c5 A
- 查询：monument unveiled 1902 Belgium France Germany Netherlands open-air factory nearby businesses
- 返回：新 2 旧 3
  - E1@15 [81463] Thiepval Memorial 于 1932 年 8 月 1 日揭幕。（关于 Thiepval Memorial；c2−；推断）
  - E2@15 [81463] Menin Gate Memorial 于 1927 年 7 月 24 日揭幕。（关于 Menin Gate Memorial；c2−；推断）
  - E3@15 [81463] Arras Memorial 于 1932 年 7 月 31 日揭幕。（关于 Arras Memorial；c2−；推断）
- 处理：E1@15 没理会；E2@15 没理会；E3@15 没理会
- 答案链：—（相连：pizza restaurant[c5]、solicitors office[c5]、fish company[c5]、Asian fusion restaurant[c5]、optician[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #16
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：1902 2002）
- 查询：landmark unveiled 1902 renovated 2002 Europe former factory site nearby businesses pizza solicitors fish Asian optician
- 返回：新 3 旧 2
  - E1@16 [29886] Hamburger's Department Store 于 1909 年新建，属于 20 世纪早期，满足“在早期 20 世纪揭幕”的条件。（关于 Hamburger's Department Store；c2+；直接）
  - E2@16 [8103] Glenfinnan Viaduct 建于19世纪末，而非20世纪早期，未满足‘在20世纪早期揭幕’的条件。（关于 Glenfinnan Viaduct；c2−；推断）
  - E3@16 [8103] Leaning Tower of Pisa 的建造始于12世纪，未在20世纪早期揭幕，未满足‘在20世纪早期揭幕’的条件。（关于 Leaning Tower of Pisa；c2−；推断）
  - E4@16 [8103] Bled Castle 建于12世纪，未在20世纪早期揭幕，未满足‘在20世纪早期揭幕’的条件。（关于 Bled Castle；c2−；推断）
- 处理：E1@16 没理会；E2@16 没理会；E3@16 没理会；E4@16 没理会
- 答案链：—（相连：European monument[c1 c2]、renovated 2002-2005[c3]、open-air factory[c4]、nearby businesses (pizza restaurant, solicitors office, fish company, Asian fusion restaurant, optician)[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏（两遍不一致，低置信）

## #17
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：1902；2002 2003 2004 2005）
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 former factory site nearby businesses
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：2004 年
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #18
- 想查：未知｜c1 c2 c3 c4 A（限定：1902 1903 1904 1905 1906 1907 1908 1909 1910；2002 2003 2004 2005 2006 2007 2008 2009 2010）
- 查询：monument unveiled 1902 1903 1904 1905 1906 Europe renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 factory site
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #19
- 想查：未知｜c1 c2 c3 c4 A
- 查询：European monument unveiled 1902 renovated 2002 2003 2004 2005 2006 2007 2008 2009 2010 former open-air factory
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

