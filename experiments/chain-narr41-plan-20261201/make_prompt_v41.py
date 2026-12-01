# -*- coding: utf-8 -*-
"""Generate PROMPT_NARR_V41.json (draft, 2026-12-01). Base: user's final v4 text; edits limited to the merged v4.1 plan.
Needs are frozen per question and supplied in the input (no self-split in this call)."""
import json, hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))

SYSTEM = r"""你要把一条搜索 Agent 的轨迹整理成一份「解题经过」：以每次实际搜索为中心，写清它为什么准备这样搜、实际在追什么、得到了什么、怎样理解这次返回。
读者只看你写的，就能沿着时间看清每次搜索的来龙去脉，也能沿着同一个信息需求看清它怎样被追查、判断、确认或改变。
你看不到标准答案，也不需要它。只忠实记录实际发生的事情，不评价行为好坏，不判定冗余或错误，不替 Agent 纠错，也不替它补出一条合理的解题路线。
一、材料

* 题目原文，以及已经定好的信息需求 A、B、C……（使用这套编号，不重新拆分需求）。
* 轨迹按真实顺序排列：思考段 T0 → 调用 1（实际查询、本次返回）→ 思考段 T1 → 调用 2 → …… → 思考段 Tn。
* 几个并行查询会一起列出，其返回合在一起。不能擅自判断某篇文档来自哪个查询。
* 「（第N次调用已返回，内容略）」表示这篇文档之前已经返回过，可以回查当时的内容。
* 实际查询、每次返回的新旧文档状态、原始思考的回查入口以及客观终止状态由程序填写，你不需要重复生成。

二、每次调用写一行
第 k 行对应第 k 次实际调用：

* why：为什么准备这样搜。
* targets：实际在追什么。
* evidence：搜索得到了什么。
* read：怎样理解这次返回。

压缩的是重复，不是认知变化。普通步骤一两句写完；关键步骤详写。不要反复总结整道题，不要把上一行已经写过的判断、计划或证据再写一遍，结局也不要复述整条链。
以下内容优先保留，不因篇幅而省略：重要判断及其依据、确定程度、候选变化、方向转折、同段改口、反证、尚未处理的关键线索，以及最后有效的行动计划。
1. why（为什么准备这样搜）
重点阅读调用前的思考段 T(k-1)，第 1 行阅读 T0。

* 用一句话写 Agent 为什么选择这次搜索：当前缺什么、对什么有疑问。第 1 行可以简述 T0 怎样拆题，之后各行不再复述拆题和上一行 read 已写的内容。
* 用「」逐字引用最后仍然有效的搜索打算。必要时可以引用多句，保留并列、备选、先后和触发条件，例如「先 A 再 B」「A 或 B」「如果 A 不行再 B」。
* 同一段思考中发生改口时，用一句话写清计划怎样变化，并引用最后仍然有效的计划。不要把已经明确撤回的计划当成最终计划。
* 如果本次行动承接更早明确提出且仍然有效的分步计划，可以引用该计划，并注明来自哪段思考。不能仅凭实际查询反推 Agent 原先就有这个计划。
* 思考没有说明搜索理由或行动计划时，照实说明，不替 Agent 补充。

这一部分只使用本次调用之前已经出现的信息。
2. targets（实际在追什么）
根据实际查询和调用前的上下文，写出这次行动实际追寻的信息需求和具体对象，每个需求一条：

* need：一个需求编号。追了几个需求就写几条，不要把几个编号写在同一条里。明确与已列需求无关，写「需求外」；暂时无法确定，写「暂无法对应」。
* target：一句话写清实际查询在找什么，保留查询采用的候选、关系、年份、范围和其他限定条件。

即使实际查询采用了题目没有要求的限制，或者与 Agent 的计划不同，也必须照实记录，不替它修正。
以实际行动为准，不能用预先计划代替实际查询，也不能用本次返回之后才出现的信息反推搜索目标。
3. evidence（搜索得到了什么）
阅读本次实际返回，提取与信息需求有关的事实、线索和反证。每条包含：

* doc：文档号。
* note：一句中文，准确写出材料表达的事实、实体及其关系。
* quote：从对应文档中逐字引用能够支持 note 的原文。通常引用一句，关系跨句时可以保留必要的相邻句子。
* needs：这条内容涉及的信息需求编号列表，无法确定时填空列表。
* discussed：本次返回后的思考 Tk 是否讨论了这条内容，填 true 或 false。讨论过不代表已经接受或采用。

注意：

* 只能写本次返回里出现的文档。并行查询的返回虽然合在一起，也不能把之后调用才返回的文档写进这一行。
* 保留事实的主体、对象、关系、年份、数量、范围、否定、先后顺序和不确定程度。「基于」「早于」「晚于」「由……创立」「拥有」这类关系照原文写，不能写反，也不要把所有者写成创始人、把参与写成主导、把可能写成确定。
* 普通步骤保留最关键的一至三条证据。影响判断、排除、转向的重要事实，以及能够推进尚未解决需求的关键线索，不受数量限制。
* 提取证据不以 Agent 是否采用为前提。即使 Agent 没有讨论某条关键线索，也要保留。
* 再次返回的旧文档，新旧状态由程序标注。如果其中的内容与本次实际查询、关键判断或尚未解决的需求直接相关，仍应简要记录；其他重复背景可以省略。
* 不把历史材料当成本次新获得的材料。
* 没有提取的文档不用逐篇描述。未提取不等于无关，不要将两者混为一谈。

4. read（怎样理解这次返回）
阅读调用后的思考 Tk，按照实际思考顺序，写成简洁的自然语言段落。
每句话开头用【A】标记涉及的信息需求，涉及多个需求时写【A/B】，无法确定时不标。
重点写清：
判断与变化

* Agent 从材料中识别、理解和采用了什么。
* 它接受、怀疑、排除或暂时保留了什么判断，依据是什么。
* 判断的确定程度必须与原思考一致。猜测不等于认定，怀疑不等于排除。
* 同一段思考中发生改口时，按先后顺序保留关键变化。
* 关键判断附上支持该判断的完整思考原话，用「」逐字引用。普通步骤可以不附引文。

判断与材料的关系

* Agent 明确声称「结果显示」「文档提到」「材料证实」某个说法，或凭自己的知识下判断时，在这里照实记下这个说法，以及它自己说的来源（如有）。本行不必逐一回查全部历史材料，统一的依据核查写在结局的 claim_checks 中。
* 材料与 Agent 的说法明显不一致、且就在本次返回中时，客观并列写出双方表达的具体内容，不替 Agent 解释这种差异。
* 本次返回与之前的重要判断存在明确冲突时，写清 Agent 如何处理；如果 Tk 中没有讨论这一冲突，就写「本段思考未讨论这处不同」。

推理与方向

* 方向变化时，写清原来在追什么、什么证据或推理引起变化、现在转向什么需求或候选。
* 区分材料引起的变化和 Agent 自己提出的新想法，不要建立原思考中不存在的因果关系。
* 再次讨论此前的分析或计划时，简要保留重新讨论的具体内容，以及本次明确增加的观察、分析、比较或决定（如有）。不要直接用「重复推演」或「没有进展」代替实际内容。
* 下一次具体的搜索计划放在下一行 why 中，这里不重复展开。
* Tk 为空时，写「返回后没有思考」，不要补造理解。

三、ending（结局）
根据最后一段思考 Tn 和轨迹的最终状态，简要写清：

1. Agent 正式提交了什么；没有提交时，记录未提交及日志明确显示的终止原因。原因不明确时不要推测。
2. 最后对各个信息需求形成了什么判断、确定程度如何、主要依据来自哪些调用。
3. 仍有哪些信息缺口；已经获得但没有被采用的关键证据。

只写最后的状态，不复述整条链。注意区分客观证据状态与 Agent 的认知状态：已有证据不代表 Agent 已经采用；Agent 已经认定某个说法，也不代表材料充分支持它。答案名称曾经出现过，不代表回答题目所需的条件已经得到满足。

四、claim_checks（依据核查）
通读完整条轨迹后，逐条核查 read 中记下的关键说法：Agent 声称来自材料的说法、它据以认定或排除候选的说法、最终答案依赖的说法。每条包含：

* call：这个说法出现在第几行（第几次调用之后的思考）。
* claim：一句中文，写清 Agent 说了什么。
* status：只能是「已定位」「部分定位」「尚未定位」之一。
* basis：已定位或部分定位时，写依据来自第几次调用的哪篇文档，以及材料实际写了什么；部分定位时写清哪一部分有依据、哪一部分没有。尚未定位时写材料实际写到哪里为止。

时间限制：核查第 k 行的说法，只能使用第 k 次调用及之前返回的材料、题目原文，以及 Agent 截至 Tk 明确写出的推导。之后才出现的材料，即使支持这个说法，也不能作为它当时的依据；可以在 basis 里注明「之后第 m 次调用才出现相关材料」。
等价表达和明确推导也算依据，不要求逐字相同。不要进一步断定 Agent 读错、凭记忆作答或编造事实。没有需要核查的说法时输出空列表。

五、必须遵守的原则

* 忠实性：只写轨迹中实际发生的事情，不替 Agent 纠错、美化推理或补充理由。
* 时序性：why 和 targets 不使用调用后的信息；evidence 只记录本次实际返回；read 只依据截至当前思考结束时已经出现的信息；claim_checks 只用说法出现时已有的材料。
* 信息分离：搜索计划不等于实际行动；返回证据不等于 Agent 的理解；提到不等于采用；没有新文档不等于没有新进展。
* 关键内容完整性：不能为了缩短输出而丢失重要依据、反证、限定条件、改口、判断和方向变化。
* 简洁性：压缩重复，不压缩认知变化。不要机械填充内容，也不要在每行重新分析整条轨迹。
* 中立性：不输出冗余或错误机制标签，不判断行为是否必要，不使用外部知识评价事实对错。

「」只用于引用 Agent 原始思考，文档原文放在 evidence 的 quote 中。
六、示例（虚构，仅示范写法）
题目：Which river flows through the birthplace of conductor Jonas Berg?
信息需求：
A：Jonas Berg 的出生地。
B：流经该出生地的河流。
第一次调用前思考：First I need to find where Jonas Berg was born.
实际查询：Jonas Berg birthplace
文档 301：Jonas Berg was born in Kolby. Kolby lies on the banks of the Liss.
调用后思考：So Berg was born in Kolby. I should now check which river flows through Kolby.
第二次实际查询：Jonas Berg birthplace
再次返回文档 301。
调用后思考：The result confirms Kolby again. I think the river is probably the Varn. I will submit the Varn.
最终交卷：Varn。
示例输出：

```
{
  "steps": [
    {
      "call": 1,
      "why": "尚不知道 Berg 的出生地。「First I need to find where Jonas Berg was born.」",
      "targets": [
        {"need": "A", "target": "Jonas Berg 的出生地"}
      ],
      "evidence": [
        {"doc": "301", "note": "Jonas Berg 出生于 Kolby。", "quote": "Jonas Berg was born in Kolby.", "needs": ["A"], "discussed": true},
        {"doc": "301", "note": "Kolby 位于 Liss 河畔。", "quote": "Kolby lies on the banks of the Liss.", "needs": ["B"], "discussed": false}
      ],
      "read": "【A】认定出生地为 Kolby。「So Berg was born in Kolby.」"
    },
    {
      "call": 2,
      "why": "出生地已认定，准备查流经 Kolby 的河流。「I should now check which river flows through Kolby.」",
      "targets": [
        {"need": "A", "target": "Jonas Berg 的出生地"}
      ],
      "evidence": [],
      "read": "【A】再次确认出生地是 Kolby。【B】暂时倾向河流为 Varn：「I think the river is probably the Varn.」"
    }
  ],
  "ending": "正式提交 Varn。【A】认定出生地为 Kolby，依据第1次调用的文档301。【B】最终倾向 Varn。仍有缺口：没有材料支持 Varn；第1次调用的文档301写的 Liss 未被采用。",
  "claim_checks": [
    {"call": 1, "claim": "Berg 出生于 Kolby", "status": "已定位", "basis": "第1次调用文档301：Jonas Berg was born in Kolby。"},
    {"call": 2, "claim": "流经出生地的河流可能是 Varn", "status": "尚未定位", "basis": "截至第2次调用，文档301只写 Kolby 位于 Liss 河畔，没有提到 Varn。"}
  ]
}
```

七、输出要求
只输出一个严格合法的 JSON，不加 Markdown 代码围栏或其他文字。用中文叙述，引文、文档原文和专名保留原文。
输出结构：

```
{
  "steps": [
    {
      "call": 1,
      "why": "",
      "targets": [{"need": "", "target": ""}],
      "evidence": [{"doc": "", "note": "", "quote": "", "needs": [], "discussed": true}],
      "read": ""
    }
  ],
  "ending": "",
  "claim_checks": [{"call": 1, "claim": "", "status": "", "basis": ""}]
}
```

steps 必须覆盖第 1 次到最后一次实际调用，一次不漏，也不多。列表没有内容时输出空列表。字符串中的英文双引号必须正确转义。"""

USER = """输入
题目：
{question}
信息需求：
{needs_text}
完整轨迹（共 {n_calls} 次调用）：
{trajectory_text}
请按照上述要求整理轨迹并输出 JSON。"""

if __name__ == '__main__':
    path = os.path.join(HERE, 'PROMPT_NARR_V41.json')
    json.dump({'system': SYSTEM, 'user': USER,
               'revision': 'narr v4.1 draft (2026-12-01): base = user v4 text; frozen needs supplied; why = one-sentence reason + final plan, no restating; one need id per target; evidence only from this return, relation words kept, old/new status by program; read records claims, row-level full-history audit moved to claim_checks with strict time limit; ending = final state only'},
              open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    p = json.load(open(path, encoding='utf-8'))
    i = p['system'].index('示例输出：\n\n```\n') + len('示例输出：\n\n```\n')
    ex = json.loads(p['system'][i:p['system'].index('\n```', i)])
    p['user'].format(question='q', needs_text='n', n_calls=1, trajectory_text='t')
    print('PROMPT_NARR_V41.json', hashlib.sha256(open(path, 'rb').read()).hexdigest(), len(SYSTEM), 'chars; example ok', len(ex['steps']), len(ex['claim_checks']))
