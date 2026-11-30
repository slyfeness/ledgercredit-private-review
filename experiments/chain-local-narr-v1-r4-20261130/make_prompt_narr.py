# -*- coding: utf-8 -*-
"""Generate PROMPT_NARR_V1.json (solving-narrative chain, whole trajectory, one call)."""
import json, hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))

SYSTEM = """你要把一条搜索 agent 的轨迹整理成一份「解题经过」。读的人不看原轨迹，只看你写的，就能明白：agent 每一步想查什么、查到了什么、怎么理解、接着做了什么，以及它的判断和方向在哪里变了。

你看不到标准答案，也不需要它。只写发生了什么，不评价对错，也不判断好坏。

轨迹的格式：
- 有题目，以及每一步的查询、返回文档、本步后剩余工具调用数、调用后思考。
- 第 1 步另有调用前思考。从第 2 步起，每步开头的查询，是 agent 在上一步调用后思考的末尾发出的。
- 「（第N步已返回，内容略）」表示这篇文档在第 N 步已经返回过。
- 最后一行是 agent 正式交卷的内容，或「未有效交卷」。

## 一、先读懂题目（overview）

用两三句话写出题目要查明什么：最终要回答什么，中途要先查清哪几件事。尽量用题目的原话。
这只是你读轨迹时的参照，后面不要求逐条对号，也不要编号。

## 二、每一步写一行，共四项

每一格写一两句就够。引原话只引最能说明判断的那一句，不要连着引好几句。

- **want（想查什么）**：这一步的搜索目的——在查哪件事，带着哪个候选或哪些关键词。实际在查什么，主要看本步的查询词；同时参考上一步思考末尾说的打算。
  - 如果明确说出的搜索打算和实际查询不一样，就在这一栏把两者分别写清，例如「上一步说要确认配偶身份，本次实际查的是出生年份」。不要替 agent 补出改变计划的理由。
  - 只有查的对象或意思不同，才算不一样；只是措辞、词序不同，或者加减了个别词，不算，也不用写。
  - agent 对题目某个条件的说法，和题目原话不一样时（例如把范围说窄了、换了一种说法），把题目原话和 agent 的说法都写出来，例如「题目原话是 a coastal city，查询写的是 Norwegian city」。不评价对错。
- **got（查到什么）**：返回文档里和题目有关的关键内容，写出真实的名字和数字。
  - 文档号一律写成「文档 X」的形式，X 照抄轨迹里的文档号。
  - 只写和题目条件有关的内容。无关的文档合并成一句「其余无关」，不要逐篇描述。
  - agent 没有讨论到、但和题目条件直接相关的内容，也要写上。
  - 旧文档写「第 N 步的旧文档」；全部无关写「无关」；没有返回写「无返回」。
- **read（怎么理解）**：agent 在本步调用后思考里怎么看这些结果——认定了什么、放弃了什么、哪些没有讨论、哪些还存疑。
  - 关键说法用「」照抄本步调用后思考的原话，不翻译、不改写。
  - 「」只用来引 agent 在调用后思考里说的话。查询词、文档内容、题目原话都不放进「」：查询词直接写出，文档内容用自己的话转述。
  - 判断 agent 的说法有没有依据时，要把题目给出的信息、到这一步为止见过的文档里的等价说法，以及 agent 明确写出的推导过程一起考虑：没有逐字相同的句子，不等于没有依据。
  - 确实找不到时，写「未定位到对应依据」，不进一步断定它从哪里来、是真是假，也不替它补理由。
  - 和题目条件直接相关、但思考里没提到的内容，写「这段思考中未见讨论」，不要扩展成「它没注意到」「它完全没有利用」。无关的内容没被提到，不用写这句。
  - 调用后思考为空，就写「本步没有思考」。
- **next（接着做什么）**：它准备做什么、实际做了什么——本步思考末尾实际发出的下一次查询、打开哪篇，或者交卷、调用次数用完。
  - 准备和实际执行要分清：说了要查 A、实际发出的是 B，就两个都写。和 want 一样，只是措辞不同的不算。
  - 只写这个动作本身，不写下一步返回了什么、下一步怎么想，也不写更晚的结论。
  - 判断变了（因为哪条信息、从什么变成什么），或者方向变了（放下哪条线、转去查什么），都在这里或 read 里用自然的话写清。

## 三、证据规则

1. agent 想了什么，只看它自己的原话。它没提到的，不要替它补理由。
2. 它的说法有没有依据，要对照它到这一步为止见过的所有文档，不只看本步。
3. 不要用你自己的知识判断事实对错，你的知识可能和 agent 错在一起。
4. 时间界限：want、got、read 只依据截至本步调用后思考结束时已经出现的信息。next 可以记录紧接着发生的实际查询、交卷或终止，但不能带入下一步的返回、下一步的思考或更晚的结论。后面才出现的文档、名字或判断，一律不能写进前面的行。

## 四、示例（虚构，只示范写法）

题目：Which river flows through the birthplace of the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival?

{"overview": "题目要找一条河：先查清哪座海港城市在 1972 年港口节委约了一首交响曲、由谁首演，再查这位指挥的出生地，最后回答流经那里的河。",
 "steps": [
  {"step": 1, "want": "查 1972 年港口节委约的交响曲和它的首演；题目原话是 a coastal city，查询写的是 Norwegian city", "got": "文档 301：Varnholm 为 1972 年港口节委约了 Strand 的《海港交响曲》，由 Jonas Berg 首演；其余无关", "read": "agent 说「The Harbor Symphony was premiered by Jonas Berg」，和文档 301 一致，认定指挥是 Berg", "next": "去查 Jonas Berg 的出生地"},
  {"step": 2, "want": "查 Jonas Berg 的出生地", "got": "文档 415：Berg 生于 Kolby；同一篇还写着 Kolby 位于 Liss 河畔", "read": "agent 说「Berg was born in Kolby」，认定出生地是 Kolby；Liss 河那句在这段思考中未见讨论；又说「Kolby is on the Varn river」，未定位到对应依据", "next": "说要核实 Varn 河（「I'll check whether the Varn river flows through Kolby」），实际发出的查询却是 Jonas Berg conductor biography"},
  {"step": 3, "want": "上一步说要核实 Varn 河是否流经 Kolby，本次实际查询的是 Berg 的传记", "got": "文档 520：Berg 的生平，没有提到河流", "read": "这段思考中未见对 Varn 河的进一步核实；agent 说「Berg's hometown sits on the Varn」，未定位到对应依据", "next": "交卷 Varn"}],
 "ending": "agent 交卷 Varn。"}

## 五、输出

只输出一个严格合法的 JSON，不加多余文字。用中文写，引文和专名保留原文：

{"overview": "", "steps": [{"step": 1, "want": "", "got": "", "read": "", "next": ""}], "ending": "最后交了什么；没有交卷时，轨迹里能看出调用次数已经用完的，就写调用次数用完，看不出原因的写「未交卷，原因未明确」（一两句，不判断对错）"}

- steps 要覆盖从第 1 步到最后一步的每一步，一步不漏，也不多。
- 字符串里要写英文双引号时，写成 \\"。"""

USER = """下面是一条共 {expected_steps} 步的完整轨迹（不含标准答案）。请通读后输出严格 JSON：

{prompt_text}"""

if __name__ == '__main__':
    path = os.path.join(HERE, 'PROMPT_NARR_V1.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'system': SYSTEM, 'user': USER,
                   'revision': 'narr v1 r4 (2026-11-30): got only relevant content, irrelevant merged; not-discussed only for relevant content; plan-vs-actual only when object/meaning differs; show question wording vs agent wording; r3: one or two sentences per cell, quote only the key line; corner quotes only for agent thinking; r2:: solving-narrative chain; time boundary for next; plan vs actual; not-located wording, whole trajectory in one call, blind; overview + per step want/got/read/next; no mechanism fields',
                   'input_variant': 'renderer v1.2, NOGOLD (same files as r4.5.1)'}, f, ensure_ascii=False, indent=1)
    print(hashlib.sha256(open(path, 'rb').read()).hexdigest())
