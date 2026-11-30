# 724__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：doctor born before 1930 died 1970s scholarship medicine university established before 1800 served 40 years city founding member organization before 1950
  - 拿到 E1@1 [81827] George R. Fisher III 在费城执业 50 年，超过四十年。（关于 George R. Fisher III；c5+；直接）
  - 拿到 E2@1 [81827] George R. Fisher III 于 2023 年去世，不在 1970 年代。（关于 George R. Fisher III；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：doctor graduated university founded before 1800 scholarship medicine served 40 years city founding member organization 1950
  - 拿到 E1@2 [73512] Murat Willis出生于1878年12月10日。（关于 Murat Willis；c1+；直接）
  - 拿到 E2@2 [73512] Murat Willis于1912年12月去世。（关于 Murat Willis；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、放过线索

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：doctor born before 1930 died 1970s scholarship medicine Harvard friend Ph.D.
  - 拿到 E1@3 [43597] Oliver Wendell Holmes 是 Tremont Street Medical School 的创始成员（关于 Oliver Wendell Holmes；c6+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：未知｜c5 c6 A
- 查询：doctor founding member organization 1950 served 40 years city medical practice
  - 拿到 E1@4 [58070] 如果该组织指的是 1846 年成立的 Ohio State Medical Society，则 Dr. George W. Boerstler 作为首任主席，是该组织的创始成员之一。（关于 George W. Boerstler；c6+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、放过线索（诊断：无据断言）

## #5
- 追：未知｜c3 c4 c7 A
- 查询：Harvard University established 1636 doctor medicine scholarship friend
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #6
- 追：未知｜c3 c6
- 查询：American College of Physicians founded 1915 founding member doctor scholarship
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #7
- 追：未知｜c5 c6
- 查询：founding member Boston Medical Society doctor 1900s 40 years practice
- 候选线：—；放弃 American Medical Association（considered but likely not the organization the doctor founded；依据 题外；不成立）；放弃 New York Academy of Medicine（considered but likely not the organization the doctor founded；依据 无依据；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #8
- 追：未知｜c6（限定：1915）
- 查询：American College of Physicians founding members 1915 doctor biography
  - 拿到 E1@8 [5117] James Cooper 是 Acacia 组织的创始成员。（关于 James Cooper；c6+；直接）
  - 拿到 E2@8 [62463] Sajous 是 Endocrine Society（前身为 Association for the Study of Internal Secretions）的首任主席，表明他是该组织的创始成员，而该组织成立于 1910 年代，早于 1950 年。（关于 de M Sajous；c6+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #9
- 追：未知｜c1 c2 c3 c4
- 查询：doctor died 1970s born 1920s scholarship medicine Cambridge University
  - 拿到 E1@9 [69192] Raphael Armattoe 于 1913 年 8 月 12 日出生，早于 1930 年。（关于 Raphael Armattoe；c1+；直接）
  - 拿到 E2@9 [69192] 他在爱丁堡（University of Edinburgh）取得医学资格，而该大学创立于 1583 年，早于 1800 年。（关于 Raphael Armattoe；c4+；直接）
  - 拿到 E3@9 [21525] Raphael Armattoe 于 1913 年 8 月出生，符合“出生于 1930 年前”。（关于 Raphael Armattoe；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、放过线索

## #10
- 追：未知｜c5 c6 A
- 查询：American College of Physicians founding member doctor 1915 Philadelphia
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #11
- 追：未知｜c5 c6
- 查询：founding member American College of Physicians doctor served Philadelphia 40 years
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #12
- 追：未知｜c1 c2 c6 A
- 查询：American College of Physicians founding member doctor 1915 biography born 1900 died 1970s
  - 拿到 E1@12 [45874] Walter Wyman 于 1848 年 8 月 17 日出生，满足“出生于 1930 年前”。（关于 Walter Wyman；c1+；直接）
  - 拿到 E2@12 [45874] Walter Wyman 在 1902 年参与创建了国际卫生局（后来的泛美卫生组织），满足“是创始成员且组织创立于 1950 年前”。（关于 Walter Wyman；c6+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、放过线索

## #13
- 追：未知｜c1 c2 c3 c4
- 查询：doctor died 1975 born 1925 scholarship medicine university 1765
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #14
- 追：未知｜c6
- 查询：American College of Physicians founded 1915 founding members doctors
  - 拿到 E1@14 [82714] Hal Foster 在 1896 年召集首次会议，创立了后来的美国耳鼻喉头颈外科学院（AAO‑HNS），该组织成立于 1896 年，早于 1950 年。（关于 Hal Foster；c6+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、放过线索

## #15
- 追：未知｜c3 c6
- 查询：American College of Physicians 1915 founding member doctor biography scholarship
  - 现在接住：E1@1、E2@1
- 候选线：—；放弃 Dr. George R. Fisher III（He died in 2023 and does not meet the 1970s death requirement (and other criteria).；依据 条件；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：有进展、放过线索、改正

## #16
- 追：未知｜c2 c5 c3（限定：1974 1975 1976 1977 1978 1979）
- 查询：doctor died 1974 1975 1976 1977 1978 1979 served 40 years city scholarship medicine
  - 拿到 E1@16 [60187] William H. Dirksen 获得了健康专业奖学金（Health Professions Scholarship Program），因此满足获奖学金学习医学的条件。（关于 William H. Dirksen；c3+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #17
- 追：未知｜c3 c5 c6 A（限定：1915 1920）
- 查询：founding member medical society 1915 1920 doctor served 40 years scholarship
- 候选线：—；放弃 Dr. George R. Fisher III（died in 2023, not in the 1970s；依据 条件；不成立）；放弃 American College of Physicians（only an organization, not a specific doctor and does not satisfy all criteria；依据 无依据；成立）；放弃 University of Pennsylvania（only a university, not a specific doctor and does not satisfy all criteria；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转、自加限定、沿限定走

