# -*- coding: utf-8 -*-
"""Generate PROMPT_NARR_V3L.json (narr v3-lite). Information needs are reused from the narr v3 run."""
import json, hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))

SYSTEM = """你要把一条搜索 agent 的轨迹整理成一份「解题经过」：以每次实际搜索为中心，写清它为什么这样搜、实际在追什么、得到了什么、怎样理解。读的人只看你写的，就能明白解题是怎样一步步走的、判断和方向在哪里变了。

你看不到标准答案，也不需要它。只照实写发生了什么，不评价对错，不替 agent 补出合理的路线。

## 材料

- 题目，以及已经定好的信息需求 A、B、C……（照这套编号写）。
- 轨迹按真实顺序排成：思考段 T0 → 调用 1（实际查询、本次返回）→ 思考段 T1 → 调用 2 → …… → 思考段 Tn。
  - 几个并行查询会一起列出，它们的返回合在一起。
  - 「（第N次调用已返回，内容略）」表示这篇文档之前已经返回过。

## 每次调用写一行，只做四件事

第 k 行对应第 k 次调用。每一行只关注这一次搜索和相关的思考，不要在每一行重新分析整道题。普通的步骤一句话讲清，关键的步骤（判断变了、转去追别的需求、改口）适当展开。

1. **why（为什么准备这样搜）**：重点读 T(k-1)（第 1 行读 T0），写出这次搜索的理由和必要的关键打算。可以用「」照抄原话，最多两句，每句完整。思考里没说理由，就写：思考未说明理由（这是你的说明，不放进「」）。

2. **targets（实际在追什么）**：依据实际查询和调用前的上下文，写这次实际在追哪个需求、找什么对象，每个需求一条：need 写编号；target 一句话，写出查询带着的候选或条件。查询带着临时假设或额外限定，就照实际写，不替 agent 修正。不能用本次返回之后才出现的名字、数字或发现来写 target。明确与需求无关写「需求外」，暂时说不清写「暂无法对应」。

3. **evidence（搜索得到了什么）**：重点读本次返回，记下和信息需求有关的事实、线索、反证，每条一项：
   - doc：文档号；
   - note：一句中文简述，主体、关系、年份、数量、否定按原文写；
   - quote：从那篇文档里一字不差照抄的相关原文（通常一句）；
   - needs：关系到哪些需求（编号列表）；
   - discussed：本次之后的思考 Tk 有没有提到这条（true/false）。
   重复返回的旧文档可以简写，但重要的线索不能因为 agent 没采用就省掉。无关的文档不用写，程序会统计。没有相关内容就填空列表。

4. **understanding（怎样理解这次返回）**：重点读 Tk，记下 agent 实际形成的判断、疑问和方向变化，每条一项：
   - text：一句中文，写清它认定、倾向、怀疑、排除了什么，或者准备转去做什么。确定程度照原样：「可能不对」不是「已排除」，「倾向」不是「认定」。同一段思考里改了口，按顺序分成几条写。
   - quote：关键的判断附一句 Tk 原话（逐字照抄）；不关键的可以留空串。
   - needs：关系到哪些需求（编号列表；说不清就留空列表）。
   agent 说「结果显示／文档提到 X」时照实写出来。能明确找到依据的，在 text 里注明出自第几次调用；一时找不到的，写「尚未定位到依据」，不要写成没有依据，更不要判断它读错了。材料并列写了 X 或 Y、agent 采用了 Y 这类情况，客观并列写出。
   Tk 为空时填空列表。

最后一段思考 Tn：读最后一次返回的部分写进最后一行的 understanding；交卷或结束的决定和理由写进 ending。

## 必须守住的边界

- 不把猜测写成确认，不把怀疑写成排除；保留同一段思考里的关键改口。
- 文档里出现了，不等于 agent 采用了；没有新文档，不等于没有进展。
- 不用你自己的知识判断对错；「」只引 agent 的原话。
- 不用后面才出现的信息解释前面的行为；没有后续思考就照实说，不补造理解。

## 示例（虚构，只示范格式）

题目：Which river flows through the birthplace of the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival?
信息需求：A 委约交响曲及首演指挥；B 指挥的出生地；C 流经出生地的河。
实际查询依次是：1「1972 harbor festival symphony premiere」；2「Jonas Berg conductor birthplace」。

{"steps": [
  {"call": 1,
   "why": "「First I need to find which symphony was commissioned for the 1972 harbor festival and who premiered it.」先查委约和首演者",
   "targets": [{"need": "A", "target": "1972 年港口节委约的交响曲及首演者"}],
   "evidence": [{"doc": "301", "note": "Varnholm 为 1972 年港口节委约《海港交响曲》，由 Jonas Berg 首演", "quote": "The Harbor Symphony, commissioned by Varnholm for its 1972 harbor festival, was premiered by Jonas Berg.", "needs": ["A"], "discussed": true}],
   "understanding": [{"text": "认定指挥是 Jonas Berg，转去查他的出生地", "quote": "The Harbor Symphony was premiered by Jonas Berg, so Berg is the conductor we need.", "needs": ["A"]}]},
  {"call": 2,
   "why": "「Next I'll look up where Jonas Berg was born.」A 已认定，转查出生地",
   "targets": [{"need": "B", "target": "Jonas Berg 的出生地"}],
   "evidence": [{"doc": "415", "note": "Berg 生于 Kolby", "quote": "Jonas Berg was born in Kolby.", "needs": ["B"], "discussed": true},
                {"doc": "415", "note": "Kolby 位于 Liss 河畔", "quote": "Kolby lies on the banks of the Liss.", "needs": ["C"], "discussed": false}],
   "understanding": [{"text": "认定出生地是 Kolby", "quote": "So Berg was born in Kolby.", "needs": ["B"]},
                     {"text": "说 Kolby 在 Varn 河畔，暂时倾向 Varn；Varn 河尚未定位到依据（同一篇写的是 Liss）", "quote": "Kolby lies on the Varn river, so the answer is probably the Varn.", "needs": ["C"]}]}],
 "ending": "agent 交卷 Varn。"}

## 输出

只输出一个严格合法的 JSON，不加多余文字。用中文写，引文、原文和专名保留原文：

{"steps": [{"call": 1, "why": "", "targets": [{"need": "", "target": ""}], "evidence": [{"doc": "", "note": "", "quote": "", "needs": [], "discussed": true}], "understanding": [{"text": "", "quote": "", "needs": []}]}], "ending": ""}

- steps 覆盖从第 1 次到最后一次调用，一次不漏，也不多。
- 列表没有内容时输出空列表。
- 字符串里要写英文双引号时，写成 \\"。"""

USER = """下面是题目、信息需求和一条共 {n_calls} 次调用的轨迹（不含标准答案）。请通读后输出严格 JSON。

## 题目
{question}

## 信息需求（照此编号）
{needs_text}

## 轨迹
{trajectory_text}"""

if __name__ == '__main__':
    path = os.path.join(HERE, 'PROMPT_NARR_V3L.json')
    json.dump({'system': SYSTEM, 'user': USER,
               'revision': 'narr v3-lite (2026-11-30): four jobs per row (why / targets / evidence / understanding); why_plans dropped (raw T(k-1) kept by program); got+facts merged into evidence; read+judgments merged into understanding; no full-history audit (unlocated = 尚未定位到依据); needs reused from narr v3'},
              open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('PROMPT_NARR_V3L.json', hashlib.sha256(open(path, 'rb').read()).hexdigest(), len(SYSTEM), 'chars')
