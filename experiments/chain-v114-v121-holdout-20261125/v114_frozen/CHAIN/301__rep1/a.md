# 301__rep1 · a

## #1
- 想查：未知｜c1 c3
- 查询：cyber fraud 2015 2020 royal family spouse law history LLM degree
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：Pawan Kumar Bansal｜c1 c2 c3 c4 c5 A
- 查询：Pawan Kumar Bansal cyber fraud royal family spouse
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4
- 查询：2023 article cyber fraud individual spouse law history LLM college firm
- 返回：新 4 旧 1
  - E1@3 [54191] Valerie Beckman 是一名律师，拥有法律学位。（关于 Valerie Beckman；c3+；直接）
  - E2@3 [54191] Valerie Beckman 与 Alexander Beckman 于 2023 年 10 月结婚。（关于 Valerie Beckman；c2−；直接）
  - E3@3 [54191] Alexander Beckman 因涉及电汇和证券欺诈被起诉。（关于 Alexander Beckman；无条件；直接）
  - E4@3 [89069] Julie Harkness Cooke 获得了剑桥大学的法学硕士（LLM）奖学金。（关于 Julie Harkness Cooke；c3+；直接）
  - E5@3 [89069] Julie Harkness Cooke 是哥伦比亚法学院的校友，拥有法律学位。（关于 Julie Harkness Cooke；c3+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会；E5@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c2 c3 A
- 查询：royal family spouse born 2011 2020 marriage law degree history LLM
- 返回：新 5 旧 0
  - E1@4 [22998] Prince William 于 2011 年与凯特·米德尔顿结婚。（关于 Prince William；c2+；直接）
- 处理：E1@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c1 c3 c4 c5
- 查询：individual cyber fraud 2015 2020 businessperson spouse law history LLM firm
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：Prince Harry｜c1 c2 c5
- 查询：Prince Harry business cyber fraud 2015 2020 Meghan Markle
- 返回：新 3 旧 2
  - E1@6 [72263] Prince Harry 与 Meghan Markle 于 2018 年 5 月在温莎城堡结婚。（关于 Prince Harry；c2+；直接）
  - E2@6 [72263] Prince Harry 与 Meghan Markle 的儿子 Archie 于 2019 年出生。（关于 Prince Harry；c5+；直接）
  - E3@6 [72263] Prince Harry 与 Meghan Markle 的女儿 Lilibet “Lili” Diana 于 2021 年出生。（关于 Prince Harry；c5+；直接）
  - E4@6 [72263] Prince Harry 与 Meghan Markle 在 2021 年为他们的女儿 Lilibet 进行公开宣布。（关于 Prince Harry；c5+；直接）
  - E5@6 [24878] Prince Harry 与 Meghan Markle 的孩子在 2022 年仍在公开活动中出现。（关于 Prince Harry；c5+；直接）
- 处理：E1@6 采纳；E2@6 采纳；E3@6 采纳；E4@6 采纳；E5@6 没理会
- 答案链：—（相连：Prince Harry[c2]、Meghan Markle[c2]、Archie[c5]、Lilibet[c5]）
- 状态：c1 ○ c2 ✔(E1@6) c3 ○ c4 ○ c5 ✔(E2@6,E3@6,E4@6) A ○
- 无据断言：这可能指的是与英国王室或其他欧洲王室有关的人。；哈里王子以商业人士身份闻名。
- 机制：有进展、放过线索、漏采证据、无据断言。档位 有进展

## #7
- 想查：Prince Harry｜c1；Meghan Markle｜c3
- 查询：Prince Harry business venture fraud 2015 2020 Meghan Markle degree law history
- 返回：新 1 旧 4
- 处理：排除 Meghan Markle（不符合c3；依据 条件 c3；理由成立）
- 答案链：—（相连：Prince Harry[c2]、Archie[c5]、Lilibet[c5]）
- 状态：c1 ○ c2 ✔(E1@6) c3 ○ c4 ○ c5 ✔(E2@6,E3@6,E4@6) A ○
- 无据断言：Prince Harry 是商业人士
- 机制：有进展、无据断言。档位 有进展

## #8
- 想查：未知｜c3 c4 A
- 查询：spouse born royal family degree law history LLM business firm name
- 返回：新 4 旧 1
  - E1@8 [45947] Cherie Blair 获得了伦敦政治经济学院的法学学位。（关于 Cherie Blair；c3+；直接）
  - E2@8 [25338] The Royal House of Ghassan 是一个被正式承认的皇室家族。（关于 Royal House of Ghassan；A+；直接）
  - E3@8 [25338] El Chemor/Gharios 家族在黎巴嫩统治了约 500 年，是 Ghassanid 国王的直系后裔。（关于 El Chemor/Gharios 家族；A+；直接）
- 处理：E1@8 没理会；E2@8 没理会；E3@8 没理会
- 答案链：British royal family（相连：Prince Harry[c2]、Archie[c5]、Lilibet[c5]）
- 状态：c1 ○ c2 ✔(E1@6) c3 ○ c4 ○ c5 ✔(E2@6,E3@6,E4@6) A ○
- 机制：原地打转、放过线索。档位 无进展

## #9
- 想查：未知｜c1 c2 c3 c4
- 查询：individual cyber fraud 2015 2020 married 2018 spouse law history degree LLM firm
- 返回：新 2 旧 3
- 处理：无
- 答案链：British royal family（相连：Prince Harry[c2]、Archie[c5]、Lilibet[c5]）
- 状态：c1 ○ c2 ✔(E1@6) c3 ○ c4 ○ c5 ✔(E2@6,E3@6,E4@6) A ○
- 机制：原地打转。档位 无进展

