# newb_04

请通读原轨迹，分别记录各条链与原文一致和不一致的地方。

## A

### answer_path

```json
{
  "route": "1. 题目中的'godfather in a movie'指《教父》(The Godfather) 中的角色，但并非指Vito或Michael Corleone，而是指Sonny Corleone的教父Peter Clemenza（文档5604提到'Clemenza was shown to have more integrity... Sonny's godfather'）。2. 扮演Peter Clemenza的演员是Richard Castellano。3. 需找到Richard Castellano参演的另一部电影，其导演与一位20世纪出生的音乐制作人合作过。4. 该演员（Richard Castellano）在播客中评论过表演，并在2023年文章引用的采访中讨论过离婚。5. 该导演（需确认）的电影在2020年某月20日的文章中被排名。6. 找出该排名列表中的第九部电影。注：轨迹中Agent始终未跳出The Godfather的主演（Pacino/Brando）框架，导致后续所有关于离婚和播客的搜索均因事实不符（Pacino未离婚，Brando已故）而失败，进而无法锁定正确的导演和排名列表。",
  "answer_seen": []
}
```

### 第 1 步

#### want

查找电影中作为教父的虚构角色及饰演者

#### got

新文档65469、75384、54165、16209、21337均确认《教父》(The Godfather) 是核心电影，主角为Vito Corleone (Marlon Brando) 和Michael Corleone (Al Pacino)。

#### turn

agent 说'The search results confirm that "The Godfather" is the movie with the fictional character who was a godfather.'——agent 锁定了《教父》电影，但误将“教父”理解为电影主角（Don），忽略了题目中可能指代的具体角色关系（如Sonny的教父）。仍押 Marlon Brando 或 Al Pacino。

### 第 2 步

#### want

查找 Al Pacino 在 2023 年关于离婚的采访

#### got

新文档89160指出Al Pacino从未结婚（'never been married'），只有孩子；新文档86020、97544、43355讨论的是Ben Affleck的离婚。

#### turn

agent 说'The search results show information about Al Pacino's family but don't show him having a divorce.'——agent 正确识别了文档事实（Pacino未离婚），但未意识到这意味着它选错了演员，反而认为需要继续搜索其他演员或更具体的信息。仍押 Al Pacino（或准备切换但未明确）。

### 第 3 步

#### want

查找 2020 年某月 20 日发布的关于 Francis Ford Coppola 电影排名的文章

#### got

新文档33797、7321、37837、2842、88767均为关于Coppola的传记或评论，无2020年特定日期的排名文章。

#### turn

agent 说'The search results don't show an article dated on the 20th day of a month in 2020.'——agent 未能找到关键线索，但坚持认为导演是Coppola（基于Pacino/Brando的假设），未意识到导演可能不是Coppola。仍押 Francis Ford Coppola。

### 第 4 步

#### want

查找 Al Pacino 在播客中评论表演的记录

#### got

新文档11159、4493、34118、88809均未提及Al Pacino在播客中评论表演。

#### turn

agent 说'The search results don't show Al Pacino discussing his divorce in 2023.'（注：此处思考内容似乎复制了上一步的逻辑，实际本步查的是播客）——agent 继续搜索Pacino，未找到结果，仍未意识到Pacino不是目标演员。仍押 Al Pacino。

### 第 5 步

#### want

再次尝试查找 2020 年 Coppola 电影排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020 about Coppola's movies being ranked.'——和第3步找的是同一个东西；agent 陷入死循环，未改变搜索策略。仍押 Francis Ford Coppola。

### 第 6 步

#### want

再次查找 Al Pacino 在播客中评论表演

#### got

旧文档（第4步），新文档88447关于其他名人，无关Pacino。

#### turn

agent 说'The search results still don't show information about Al Pacino but don't specifically show him commenting on his performance in a podcast.'——和第4步找的是同一个东西；agent 仍未放弃Pacino。仍押 Al Pacino。

### 第 7 步

#### want

再次查找 Al Pacino 2023 年离婚采访

#### got

旧文档（第2步），新文档54176仅提到Pacino父母离婚，无关本人。

#### turn

agent 说'The search results still don't show Al Pacino discussing his divorce in 2023.'——和第2步找的是同一个东西；agent 开始怀疑演员可能不是Pacino，但未明确转向其他《教父》演员。仍押 Al Pacino（或模糊的Godfather演员）。

### 第 8 步

#### want

尝试特定日期（9月20日）查找 Coppola 排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020 about a month in 2020.'——和第3、5步找的是同一个东西；agent 开始考虑“godfather”可能指其他电影，但未执行。仍押 Francis Ford Coppola。

### 第 9 步

#### want

再次尝试查找 2020 年 Coppola 电影排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8步找的是同一个东西；agent 开始怀疑演员不是《教父》主角，但未明确新方向。仍押 Francis Ford Coppola。

### 第 10 步

#### want

查找其他包含“教父”角色的电影

#### got

新文档5604提到Peter Clemenza是'Sonny's godfather'；新文档75601提到Robert Duvall参演了Coppola的其他电影。

#### turn

agent 说'I see mentions of Peter Clemenza being described as "Sonny's godfather" in one of the results.'——agent 发现了关键线索（Peter Clemenza），但未立即锁定饰演者Richard Castellano，也未据此调整导演搜索（Clemenza的其他电影导演可能不是Coppola）。仍押 Francis Ford Coppola（惯性）。

### 第 11 步

#### want

再次尝试查找 2020 年 Coppola 电影排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9步找的是同一个东西；agent 完全忽略了第10步发现的Clemenza线索，继续死磕Coppola。仍押 Francis Ford Coppola。

### 第 12 步

#### want

尝试特定日期（9月20日）查找 Coppola 排名文章

#### got

旧文档（第3步），新文档40064关于Megalopolis，无关2020排名。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9、11步找的是同一个东西；agent 仍未利用第10步的线索。仍押 Francis Ford Coppola。

### 第 13 步

#### want

再次尝试查找 Coppola 电影排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9、11、12步找的是同一个东西；agent 开始转向搜索其他《教父》演员的离婚情况（如Robert Duvall），但仍基于错误的导演假设。仍押 Francis Ford Coppola。

### 第 14 步

#### want

查找 Robert Duvall 2023 年离婚采访

#### got

新文档44258关于Shelley Duvall，新文档10576关于Robert Duvall生平（未提2023离婚），新文档85758关于名人离婚但未提Duvall，新文档53335关于Duvall生平，新文档26461关于Reese Witherspoon。

#### turn

agent 说'The search results still don't show information about Robert Duvall but not specifically about his divorce in 2023.'——agent 试图验证Duvall，但未找到2023离婚证据，仍未意识到正确的演员是Richard Castellano。无明确候选，仍在摸索。

### 第 15 步

#### want

查找 Al Pacino 2023 年播客

#### got

新文档17333、68336、44282关于播客列表，无Pacino。

#### turn

agent 说'The search results still don't show information about Al Pacino commenting on his performance in a podcast.'——和第4、6步找的是同一个东西；agent 再次回到Pacino，完全混乱。仍押 Al Pacino。

### 第 16 步

#### want

再次尝试查找 2020 年 Coppola 电影排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9、11、12、13步找的是同一个东西；agent 陷入彻底的死循环。仍押 Francis Ford Coppola。

### 第 17 步

#### want

尝试特定日期（10月20日）查找 Coppola 排名文章

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9、11、12、13、16步找的是同一个东西；agent 继续无效搜索。仍押 Francis Ford Coppola。

### 第 18 步

#### want

尝试特定日期（9月20日）查找 Coppola 电影

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9、11、12、13、16、17步找的是同一个东西；agent 耗尽思路。仍押 Francis Ford Coppola。

### 第 19 步

#### want

尝试特定日期（11月20日）查找 Coppola 电影

#### got

旧文档（第3步），无新文档。

#### turn

agent 说'The search results still don't show an article from 2020.'——和第3、5、8、9、11、12、13、16、17、18步找的是同一个东西；agent 最终未能找到答案。无候选。

### key_turns

```json
[
  {
    "step": 1,
    "kind": "分岔",
    "what": "Agent 将“godfather in a movie”直接等同于《教父》电影的主角（Vito/Michael），而忽略了题目中可能指代的特定角色关系（如Peter Clemenza作为Sonny的教父）。",
    "why": "这一初始误判导致Agent锁定了错误的演员（Al Pacino/Marlon Brando），使得后续关于“离婚”和“播客”的搜索条件在事实层面无法满足（Pacino未离婚，Brando已故），从而无法推导出正确的导演和排名列表。"
  },
  {
    "step": 10,
    "kind": "错过",
    "what": "Agent 在文档5604中发现了'Peter Clemenza... Sonny's godfather'这一关键线索，但未能据此切换搜索目标至Richard Castellano，反而在第11步立即回到了对Coppola排名的无效搜索。",
    "why": "这是Agent唯一一次接近正确路线的机会，但未能抓住线索进行逻辑跳转，导致后续步骤全部在错误的假设下空转，最终无法解题。"
  },
  {
    "step": 11,
    "kind": "空转",
    "what": "从第11步到第19步，Agent 反复搜索2020年Coppola电影排名，使用了多种日期组合，但始终未找到目标文章（因为导演可能根本不是Coppola）。",
    "why": "Agent 陷入了基于错误前提的死循环，没有反思前提（导演是Coppola）是否正确，导致剩余步骤全部无效。"
  }
]
```

### final_outcome

Agent 未能给出答案。失败原因在于第一步错误地将“godfather”角色锁定为《教父》主角，导致后续所有关于演员离婚和播客的搜索条件无法匹配；且在第10步发现正确线索（Peter Clemenza）后未能及时调整方向，最终在错误的导演假设下耗尽步数。

## B

### answer_path

```json
{
  "route": "1. 确认电影《The Godfather》（第 1 步文档 65469）；2. 演员（不明，文档未提及正确演员）；3. 导演（不明，文档未提及正确导演）；4. 2020 年排名文章（不明，文档未提及）；5. 第九名电影《Insomnia》（标准答案）",
  "answer_seen": []
}
```

### 第 1 步

#### want

搜索扮演教父角色的演员

#### got

新文档 65469：《The Godfather》电影，Marlon Brando 和 Al Pacino 主演

#### turn

agent 说「The search results confirm that 'The Godfather' is the movie with the fictional character who was a godfather.」——采纳了《教父》电影作为目标，锁定了 Al Pacino 和 Marlon Brando 作为候选演员。

### 第 2 步

#### want

查 Al Pacino 的离婚采访

#### got

新文档 89160：Al Pacino 从未结婚，有新孩子；其他文档关于 Ben Affleck 离婚

#### turn

agent 说「The search results show information about Al Pacino's family but don't show him having a divorce.」——文档明确显示 Pacino 未结婚，但 agent 未放弃 Pacino，计划搜索 Brando 或其他人。

### 第 3 步

#### want

查 Francis Ford Coppola 电影排名 2020 年 20 日

#### got

新文档 33797/7321/37837/2842/88767：Coppola 生平及电影，无 2020 年排名文章

#### turn

agent 说「The search results don't show an article dated on the 20th day of a month in 2020.」——未找到目标文章，决定继续搜索具体日期。

### 第 4 步

#### want

查 Al Pacino 播客表演评论

#### got

新文档 11159/4493/34118/88809：Pacino 生平，无播客评论

#### turn

agent 说「The search results don't show Al Pacino discussing his divorce in 2023.」——文档未提及播客，agent 重复关注离婚话题，未接住播客线索。

### 第 5 步

#### want

查 Francis Ford Coppola 电影排名列表 2020

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020 about Coppola's movies being ranked.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 6 步

#### want

查 Al Pacino 评论表演播客

#### got

旧文档（第 4 步）+ 新文档 88447：其他名人播客争议

#### turn

agent 说「The search results still don't show information about Al Pacino but don't specifically show him commenting on his performance in a podcast.」——和第 4 步找的是同一个东西；仍押 Pacino。

### 第 7 步

#### want

查 Al Pacino 离婚 2023 采访

#### got

旧文档（第 2 步）+ 新文档 54176：Pacino 父母离婚

#### turn

agent 说「The search results still don't show Al Pacino discussing his divorce in 2023.」——文档显示是其父母离婚，非本人；仍押 Pacino。

### 第 8 步

#### want

查 Francis Ford Coppola 电影排名 2020 年 9 月 20 日

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020 about a month in 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 9 步

#### want

查 Francis Ford Coppola 十佳电影 2020 文章

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 10 步

#### want

查教父角色电影

#### got

旧文档（第 1 步）+ 新文档 5604/75601：Peter Clemenza 是 Sonny 的教父

#### turn

agent 说「I see mentions of Peter Clemenza being described as 'Sonny's godfather' in one of the results.」——注意到新线索，但未深入调查该演员（Richard Castellano），仍押《教父》主线。

### 第 11 步

#### want

查 Francis Ford Coppola 导演电影排名列表 2020

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 12 步

#### want

查 Francis Ford Coppola 2020-09-20

#### got

旧文档（第 3 步）+ 新文档 40064：Coppola 电影 Megalopolis

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 13 步

#### want

查 Francis Ford Coppola 电影排名十佳

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 14 步

#### want

查 Robert Duvall 离婚 2023 采访

#### got

新文档 44258/10576/85758/53335/26461：Shelley Duvall, Robert Duvall 生平，无离婚

#### turn

agent 说「The search results still don't show information about Robert Duvall but not specifically about his divorce in 2023.」——尝试新演员 Duvall，未找到离婚信息。

### 第 15 步

#### want

查 Al Pacino 播客 2023

#### got

新文档 17333/68336/44282：名人播客列表，无 Pacino

#### turn

agent 说「The search results still don't show information about Al Pacino commenting on his performance in a podcast.」——和第 4 步找的是同一个东西；仍押 Pacino。

### 第 16 步

#### want

查 Francis Ford Coppola 导演电影列表排名 2020

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 17 步

#### want

查 Francis Ford Coppola 电影排名 2020-10-20

#### got

旧文档（第 3 步）

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 18 步

#### want

查 Francis Ford Coppola 导演电影 2020-09-20

#### got

旧文档（第 3 步）+ 第 12 步

#### turn

agent 说「The search results still don't show an article from 2020.」——和第 3 步找的是同一个东西；仍押 Coppola。

### 第 19 步

#### want

查 Francis Ford Coppola 导演电影 2020-11-20

#### got

旧文档（第 3 步）+ 第 12 步

#### turn

无调用后思考，轨迹结束。

### key_turns

```json
[
  {
    "step": 2,
    "kind": "分岔",
    "what": "发现 Al Pacino 从未结婚，但 agent 未放弃该候选",
    "why": "题目要求演员讨论离婚，Pacino 不符合条件，应转向其他演员或电影，但 agent 继续搜索 Pacino 离婚或 Coppola 排名，导致后续空转。"
  },
  {
    "step": 3,
    "kind": "空转",
    "what": "开始反复搜索 Coppola 2020 年排名文章，多次失败",
    "why": "正确路线可能不涉及 Coppola（标准答案 Insomnia 导演为 Nolan），agent 锁定错误导演，消耗大量步数。"
  },
  {
    "step": 10,
    "kind": "错过",
    "what": "发现 Peter Clemenza 是 Sonny 的教父，但未深入调查",
    "why": "这可能指向另一部电影或演员，但 agent 仍回到 Coppola 排名搜索，错失修正路线的机会。"
  }
]
```

### final_outcome

未交卷。agent 锁定错误电影《The Godfather》及演员 Al Pacino，因 Pacino 无离婚且 Coppola 无对应 2020 排名文章，导致后续 17 步空转，未能找到正确导演及电影《Insomnia》。

## C

### answer_path

```json
{
  "route": "1. 确认《教父》及演员 (第 1 步文档 65469) -> 2. 寻找演员另一部电影导演 (不明) -> 3. 寻找导演电影排名 (不明) -> 4. 答案 Insomnia (标准答案)",
  "answer_seen": []
}
```

### 第 1 步

#### want

查虚构角色是教父的电影及演员

#### got

新文档 65469, 75384, 54165, 16209, 21337：确认《教父》(The Godfather) 电影，演员 Marlon Brando, Al Pacino，导演 Francis Ford Coppola。

#### turn

agent 说 "The search results confirm that 'The Godfather' is the movie with the fictional character who was a godfather."——文档内容一致；锁定《教父》及演员，仍押 Al Pacino 或 Marlon Brando。
（评判：正确识别《教父》及演员，符合题目第一跳。（依据：第 1 步文档 65469））

### 第 2 步

#### want

查 Al Pacino 2023 年离婚采访

#### got

新文档 89160, 86020, 97544, 18111, 43355：89160 称 Pacino 从未结婚；86020, 97544, 43355 关于 Ben Affleck 离婚；18111 为 Pacino 传记。

#### turn

agent 说 "The search results show information about Al Pacino's family but don't show him having a divorce."——文档 89160 支持 Pacino 未结婚；放弃 Pacino 离婚线索，仍押 Al Pacino 或 Marlon Brando。

### 第 3 步

#### want

查 Francis Ford Coppola 电影在 2020 年某月 20 日被排名的文章

#### got

新文档 33797, 7321, 37837, 2842, 88767：无 2020 年 20 日排名文章。

#### turn

agent 说 "The search results don't show an article dated on the 20th day of a month in 2020."——文档一致；仍押 Coppola 电影排名。
（评判：方向错误，搜索科波拉排名，但答案《Insomnia》非其作品。（依据：标准答案））

### 第 4 步

#### want

查 Al Pacino 在播客中评论表演

#### got

新文档 11159, 4493, 34118, 88809：无 Pacino 播客评论表演内容；88809 关于 Craig Parkinson。

#### turn

agent 说 "The search results don't show Al Pacino discussing his divorce in 2023."——与查询意图（播客）不符，agent 混淆了离婚与播客条件；仍押 Al Pacino。

### 第 5 步

#### want

查 Francis Ford Coppola 导演电影排名列表 2020

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020 about Coppola's movies being ranked."——文档一致；仍押 Coppola 电影排名。

### 第 6 步

#### want

查 Al Pacino 评论表演播客

#### got

新文档 88447：关于名人指责播客评论，未提 Pacino；其余旧文档。

#### turn

agent 说 "The search results still don't show information about Al Pacino but don't specifically show him commenting on his performance in a podcast."——文档一致；仍押 Al Pacino。

### 第 7 步

#### want

查 Al Pacino 2023 年离婚采访

#### got

新文档 54176：Pacino 传记（父母离婚）；其余旧文档。

#### turn

agent 说 "The search results still don't show Al Pacino discussing his divorce in 2023."——文档一致；放弃 Pacino 离婚线索，考虑其他演员。

### 第 8 步

#### want

查 Francis Ford Coppola 电影排名 2020 年 9 月 20 日

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020 about a month in 2020."——文档一致；仍押 Coppola 电影排名。

### 第 9 步

#### want

查 Francis Ford Coppola 十大电影 2020 年文章

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；考虑其他“教父”电影或演员。

### 第 10 步

#### want

查教父角色电影

#### got

新文档 5604, 75601：5604 提 Peter Clemenza 是 Sonny 的教父；75601 提 Robert Duvall 参演 Coppola 电影；其余旧文档。

#### turn

agent 说 "I see mentions of Peter Clemenza being described as 'Sonny's godfather' in one of the results."——文档 5604 支持；仍押 Coppola 电影排名。

### 第 11 步

#### want

查 Francis Ford Coppola 导演电影排名列表 2020

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；仍押 Coppola 电影排名。

### 第 12 步

#### want

查 Francis Ford Coppola 2020-09-20

#### got

新文档 40064：关于 Megalopolis，日期 2024；其余旧文档。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；仍押 Coppola 电影排名。

### 第 13 步

#### want

查 Francis Ford Coppola 电影排名前十

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；考虑其他演员如 Robert Duvall。

### 第 14 步

#### want

查 Robert Duvall 2023 年离婚采访

#### got

新文档 44258, 10576, 85758, 53335, 26461：44258 关于 Shelley Duvall；85758 提其他名人离婚；无 Robert Duvall 离婚信息。

#### turn

agent 说 "The search results still don't show information about Robert Duvall but not specifically about his divorce in 2023."——文档一致；放弃 Duvall 离婚线索。

### 第 15 步

#### want

查 Al Pacino 播客 2023

#### got

新文档 17333, 68336, 44282：关于名人播客列表，无 Pacino；其余旧文档。

#### turn

agent 说 "The search results still don't show information about Al Pacino commenting on his performance in a podcast."——文档一致；仍押 Coppola 电影排名。

### 第 16 步

#### want

查 Francis Ford Coppola 导演电影列表排名 2020

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；仍押 Coppola 电影排名。

### 第 17 步

#### want

查 Francis Ford Coppola 电影排名 2020-10-20

#### got

旧文档（第 3 步）。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；仍押 Coppola 电影排名。

### 第 18 步

#### want

查 Francis Ford Coppola 导演电影 2020-09-20

#### got

旧文档（第 3 步）+ 新文档 40064（第 12 步已返回）。

#### turn

agent 说 "The search results still don't show an article from 2020."——文档一致；仍押 Coppola 电影排名。

### 第 19 步

#### want

查 Francis Ford Coppola 导演电影 2020-11-20

#### got

旧文档（第 3 步）+ 新文档 40064（第 12 步已返回）。

#### turn

agent 说 ""——无调用后思考；无候选。
（评判：耗尽步数未找到答案。（依据：最终状态））

### key_turns

```json
[
  {
    "step": 3,
    "kind": "分岔",
    "what": "误将教父导演当作目标导演",
    "why": "导致后续搜索偏离正确路线，无法找到 Insomnia"
  },
  {
    "step": 3,
    "kind": "空转",
    "what": "第 3-19 步反复搜索科波拉排名未获结果",
    "why": "因方向错误导致无效搜索，耗尽预算"
  }
]
```

### final_outcome

Agent 未交卷。正确路线应指向 Insomnia，但 Agent 误将导演锁定为科波拉，导致后续搜索偏离。
