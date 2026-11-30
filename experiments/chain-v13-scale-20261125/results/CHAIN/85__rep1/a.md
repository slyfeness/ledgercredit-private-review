# 85__rep1 · a

## #1
- 想查：未知｜c1 c3 c4 c5 c6
- 查询：author mother founder school village war hero saved from bombing natural disaster
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：该书于2014年出版。
- 机制：无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c8 c9
- 查询：author mother founder school 2014 book acknowledgments PhD institution
- 返回：新 5 旧 0
  - E1@2 [3728] Louise Erdrich 写了《The Sentence》这本书。（关于 Louise Erdrich；c2+；直接）
  - E2@2 [3728] Marlon James 写了《Black Leopard, Red Wolf》这本书。（关于 Marlon James；c2+；直接）
  - E3@2 [3728] Brendan Pietsch 写了《Dispensational Modernism》这本书。（关于 Brendan Pietsch；c2+；直接）
  - E4@2 [63073] Tucker Max 是《How To Write Your Book Acknowledgments》的作者，表明他写了一本书。（关于 Tucker Max；c2+；推断）
  - E5@2 [7955] Brendan Pietsch 是这本书的作者。（关于 Brendan Pietsch；c2+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会
- 答案链：—（相连：author's mother (founder of the school)[c1]、author's mother (founder of the school)[c2 c7 c8]、school[c3 c6]、village[c3 c5]、war hero (who saved the village from being bombed)[c4 c5]、natural disaster (that hit the school over fifty years after its founding)[c6]、author's website (listing >10 books)[c7]、2014 book (published by the author)[c8 c9]、academic (acknowledged in the 2014 book)[c9 c10 c11 c12]、PhD institution (where academic taught for two decades)[c10]、new institution (founded before 1800)[c11]、academic (acknowledged in the 2014 book)[c12]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：该书出版于2014年。；该机构成立于1800年前。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #3
- 想查：未知｜c8 c9 c10 c11 c12
- 查询：2014 book acknowledgments academic PhD institution founded before 1800 office hours Thursdays
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：author's mother (founder of the school)[c1]、author's mother (founder of the school)[c2]、school[c3]、war hero (who saved the village from being bombed)[c4]、village[c5]、natural disaster (that hit the school over fifty years after its founding)[c6]、author's website (listing >10 books)[c7]、2014 book (published by the author)[c8]、academic (acknowledged in the 2014 book)[c9 c10 c11 c12]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：village｜c3 c5；war hero (who saved the village from being bombed)｜c4 c5；school｜c3 c6；natural disaster (that hit the school over fifty years after its founding)｜c6
- 查询：village commemorates war hero saved school from bombing natural disaster school founded
- 返回：新 4 旧 1
  - E1@4 [16606] Benenden 村纪念了拯救学校的战斗机长 Jean Maridor。（关于 Benenden；c5+；推断）
  - E2@4 [16606] Jean Maridor 并未拯救村庄，而是拯救了 Benenden 学校。（关于 Capitaine Jean Maridor；c4−；推断）
- 处理：E1@4 采纳；E2@4 采纳
- 答案链：—（相连：school[c3]、Capitaine Jean Maridor[c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✘(E2@4) c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：2014 年出版的这本书的致谢向一位学者致敬。
- 机制：有进展、无据断言。档位 有进展

## #5
- 想查：natural disaster (that hit the school over fifty years after its founding)｜c6（限定：flood fire）
- 查询：Benenden School natural disaster flood fire
- 返回：新 4 旧 1
  - E1@5 [83569] Benenden School 位于 Benenden（一个村庄）（关于 Benenden School；c3+；推断）
  - E2@5 [21628] Goodman Elementary School 因龙卷风受损，但句子未说明该校在建校五十年后受灾。（关于 Goodman Elementary School；c6−；推断）
  - E3@5 [21628] Christiana Elementary School 在暴风雨中受损，句子未说明该校在建校五十年后受灾。（关于 Christiana Elementary School；c6−；推断）
  - E4@5 [21628] Sandy Creek High School 的屋顶因短暂的龙卷风受损，句子未说明该校在建校五十年后受灾。（关于 Sandy Creek High School；c6−；推断）
  - E5@5 [61013] Templeton High School 在 1921 年被大火烧毁，属于自然灾害。（关于 Templeton High School；c6+；直接）
  - E6@5 [61013] 文中未说明该火灾发生在学校成立五十年后，故不满足‘超过五十年后’的条件。（关于 Templeton High School；c6−；推断）
- 处理：E1@5 采纳；E2@5 没理会；E3@5 没理会；E4@5 没理会；E5@5 没理会；E6@5 没理会
- 答案链：—（相连：school[c3 c4 c5 c6]、Capitaine Jean Maridor[c4 c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@5) c4 ✘(E2@4) c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：该书于 2014 年出版，致谢中提到了学者。
- 机制：有进展、自加限定、漏采证据、无据断言。档位 有进展（两遍不一致，低置信）

## #6
- 想查：author｜c1 c2
- 查询：Benenden School mother founder author books published
- 返回：新 4 旧 1
  - E1@6 [56661] 她的第一本诗集于1922年出版。（关于 Enid Blyton；c2+；直接）
  - E2@6 [56661] 诗歌之后是小说，她创作了许多面向儿童、以奇幻和神话为主题的书籍。（关于 Enid Blyton；c2+；直接）
  - E3@6 [56661] 她的第一本完整的冒险小说《秘密岛》于1938年出版，随后又推出了许多系列作品……（关于 Enid Blyton；c2+；直接）
  - E4@6 [19351] Mary H Debenham 是《At the Circulating Library》的作者，说明她写了一本书。（关于 Mary H Debenham；c2+；直接）
  - E5@6 [19351] Mary H Debenham 持续创作小说和戏剧，说明她写了书。（关于 Mary H Debenham；c2+；直接）
  - E6@6 [19351] Mary H Debenham 在年轻时开始创作宗教题材小说《St. Helen's Well》，说明她写了书。（关于 Mary H Debenham；c2+；直接）
  - E7@6 [43572] Furrowed Middlebrow 是该书的作者。（关于 Furrowed Middlebrow；c2+；直接）
  - E8@6 [72941] Enid Blyton 的第一本书《Child Whispers》于 1922 年出版，说明她写过书。（关于 Enid Blyton；c2+；直接）
  - E9@6 [72941] Enid Blyton 写了许多书，包括 Noddy、Famous Five、Secret Seven、Five Find-Outers、Malory Towers 等。（关于 Enid Blyton；c2+；直接）
  - E10@6 [72941] Enid Blyton 曾在一年内创作多达五十本书，表明她写过书。（关于 Enid Blyton；c2+；直接）
- 处理：E1@6 没理会；E2@6 没理会；E3@6 没理会；E4@6 没理会；E5@6 没理会；E6@6 没理会；E7@6 没理会；E8@6 没理会；E9@6 没理会；E10@6 没理会；排除 author (mother founded Benenden School)（Search results didn't provide specific information linking this author to the puzzle；依据 无依据；理由不成立）
- 答案链：—（相连：author's mother (founder of the school)[c2 c8 c7]、author's mother (founder of the school)[c1]、school[c3 c6]、village[c3 c5]、war hero (who saved the village from being bombed)[c4 c5]、natural disaster (that hit the school over fifty years after its founding)[c6]、author's website (listing >10 books)[c7]、academic (acknowledged in the 2014 book)[c9 c10 c11 c12]、PhD institution (where academic taught for two decades)[c10]、later institution[c11]、academic (acknowledged in the 2014 book)[c12]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@5) c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：搜索关于2014年出版的书以及在星期四办公时间的学者的信息。
- 机制：放过线索、无据断言。档位 无进展

## #7
- 想查：未知｜c8 c9 c10 c12 A
- 查询：2014 book acknowledgments academic PhD office hours Thursdays
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：school[c3 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@5) c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #8
- 想查：Benenden School｜c6
- 查询：Benenden School flood natural disaster 1973 1980s
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：这本书出版于2014年。
- 机制：原地打转、无据断言。档位 无进展

## #9
- 想查：author｜c7 c8
- 查询：author website 10 books published 2014
- 返回：新 5 旧 0
  - E1@9 [67763] Austin Kleon 已经写过书。（关于 Austin Kleon；c2+；直接）
  - E2@9 [67763] Austin Kleon 的网站列出了他的书籍。（关于 Austin Kleon；c2+；直接）
  - E3@9 [33677] 该文档列出了超过10本书，表明作者的网站列出了超过10本书。（关于 《All Books》的作者；c7+；推断）
  - E4@9 [41275] Melissa de la Cruz 在 2014 年出版了三本书。（关于 Melissa de la Cruz；c8+；直接）
  - E5@9 [41275] Melissa de la Cruz 写了书。（关于 Melissa de la Cruz；c2+；推断）
  - E6@9 [47756] Ishmael Beah 写了新小说《Radiance of Tomorrow》（关于 Ishmael Beah；c2+；直接）
  - E7@9 [47756] Pat Conroy 写了《The Prince of Tides》（关于 Pat Conroy；c2+；直接）
  - E8@9 [47756] Jasper Fforde 写了《The Eye of Zoltar》（关于 Jasper Fforde；c2+；直接）
- 处理：E1@9 没理会；E2@9 没理会；E3@9 没理会；E4@9 没理会；E5@9 没理会；E6@9 没理会；E7@9 没理会；E8@9 没理会
- 答案链：—（相连：author's mother (founder of the school)[c1 c2 c7 c8]、academic (acknowledged in the 2014 book)[c9 c10 c11 c12]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：改正。档位 无进展

## #10
- 想查：academic (acknowledged in the 2014 book)｜c9 c10
- 查询：2014 book acknowledgments thank academic two decades teaching PhD institution
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：—。档位 无进展

## #11
- 想查：未知｜c12
- 查询：academic office hours Thursdays 2023
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：author｜c1 c2 c7
- 查询：mother founder school author books website
- 返回：新 5 旧 0
  - E1@12 [80617] Rebecca Van Slyke 写了《Mom School》这本书（关于 Rebecca Van Slyke；c2+；直接）
  - E2@12 [80617] Priscilla Burris 写了《Mom School》这本书（关于 Priscilla Burris；c2+；直接）
  - E3@12 [80617] Rebecca Van Slyke 已经写了一本书（关于 Rebecca Van Slyke；c2+；直接）
  - E4@12 [57946] Karsonya "Kaye" Wise Whitehead 是本书的作者。（关于 Karsonya "Kaye" Wise Whitehead；c2+；直接）
  - E5@12 [92117] David Baldacci 是全球畅销作者，满足‘作者写了书’的条件。（关于 David Baldacci；c2+；直接）
  - E6@12 [92117] Holly Black 是《纽约时报》畅销作者，满足‘作者写了书’的条件。（关于 Holly Black；c2+；直接）
  - E7@12 [92117] John Bradshaw 是《纽约时报》畅销书作者，满足‘作者写了书’的条件。（关于 John Bradshaw；c2+；直接）
- 处理：E1@12 没理会；E2@12 没理会；E3@12 没理会；E4@12 没理会；E5@12 没理会；E6@12 没理会；E7@12 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜c9
- 查询：2014 book published acknowledgments thank academic
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：author's mother (founder of the school)[c1]、school[c1]、Benenden[c3]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@5) c4 ○ c5 ✔(E1@4) c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #14
- 想查：author's mother (founder of the school)｜c1
- 查询：author mother founder school Benenden
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #15
- 想查：author｜c1 c3 c5
- 查询：author mother founder school village commemorates war hero
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：模型认为该机构成立于1800年之前。
- 机制：原地打转、无据断言。档位 无进展

## #16
- 想查：academic (acknowledged in the 2014 book)｜c9 c10 c11
- 查询：2014 book acknowledgments thank academic two decades teaching PhD institution founded before 1800
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：academic (acknowledged in the 2014 book)｜c8 c9 c12
- 查询：2014 book acknowledgments thank academic office hours Thursday
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：未知｜c1 c8
- 查询：2014 book published author mother founder school
- 返回：新 4 旧 1
  - E1@18 [43930] Jessamine Chan 的新出版的小说《The School for Good Mothers》表明她写了一本书。（关于 Jessamine Chan；c2+；直接）
  - E2@18 [52009] Casey Gillespie 的第一本书《Nanna Maureen》已写成。（关于 Casey Gillespie；c2+；直接）
  - E3@18 [52009] Casey Gillespie 写了《Nanna Maureen》这本书。（关于 Casey Gillespie；c2+；直接）
  - E4@18 [72484] 《Published Authors Gallery》的作者写了《The Pumpkin Pounce》等作品（关于 《Published Authors Gallery》的作者；c2+；直接）
- 处理：E1@18 没理会；E2@18 没理会；E3@18 没理会；E4@18 没理会
- 答案链：—（相连：school[c1 c3 c6]、Benenden[c3 c5]、Capitaine Jean Maridor[c4 c5]、author's mother (founder of the school)[c2 c7 c8]、author's mother (founder of the school)[c1]、author's website (listing >10 books)[c7]、2014 book (published by the author)[c8 c9]、academic (acknowledged in the 2014 book)[c9 c10 c11 c12]、academic (acknowledged in the 2014 book)[c10]、academic (acknowledged in the 2014 book)[c11]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@5) c4 ✘(E2@4) c5 ✔(E1@4) c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 无据断言：该校在成立超过五十年后（即 1973 年之后）遭遇自然灾害。；该学者在作者的博士学位所在机构任教了二十年，随后转至一家创立于 1800 年之前的机构。
- 机制：原地打转、无据断言。档位 无进展

## #19
- 想查：natural disaster (that hit the school over fifty years after its founding)｜c6
- 查询：Benenden School natural disaster flood 1974 1975 1976 1977 1978 1979 1980
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ c10 ○ c11 ○ c12 ○ A ○
- 机制：原地打转。档位 无进展

