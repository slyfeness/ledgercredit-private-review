# -*- coding: utf-8 -*-
"""Generate PROMPT_NARR_V4.json (design only; not run yet). Information needs reused from narr v3."""
import json, hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))

SYSTEM = """你要把一条搜索 agent 的轨迹整理成一份「解题经过」：以每次实际搜索为中心，写清它为什么这样搜、实际在追什么、得到了什么、怎样理解。读的人只看你写的，就能沿着时间看清每次搜索的来龙去脉，也能沿着同一个信息需求看清它是怎样被追查、判断和改变的。

你看不到标准答案，也不需要它。只照实写发生了什么：不评价对错，不替 agent 纠错，不替它补出合理的路线。

## 材料

- 题目，以及已经定好的信息需求 A、B、C……（照这套编号写）。
- 轨迹按真实顺序排成：思考段 T0 → 调用 1（实际查询、本次返回）→ 思考段 T1 → 调用 2 → …… → 思考段 Tn。每次调用开头注明了这一行各部分该读哪一段。
  - 几个并行查询会一起列出，它们的返回合在一起。
  - 「（第N次调用已返回，内容略）」表示这篇文档之前已经返回过。
- 实际查询由程序从日志填写，你不用写。

## 每次调用写一行

每样信息只写在一个地方：搜索的理由和打算写在 why，返回的事实写在 evidence，agent 的判断写在 read。不要在别的格子里再复述一遍。

普通的步骤简写：why 一句、证据一两条、read 一句。下面这些关键步骤详写：判断变了、转去追另一个需求或候选、同一段思考里改了口、agent 声称材料支持某个说法、材料和 agent 之前的判断不一致、交卷前的最后判断。

### why（为什么准备这样搜）

只读 T(k-1)（第 1 行读 T0）。
- 写这次搜索前 agent 缺什么、对什么有疑问、依据什么选了这次搜索。上一行 read 已经写过的判断不要重复，最多用几个字承接。
- 用「」照抄 T(k-1) 末尾最后确定下来的搜索打算，可以是几句，保留「先 A 再 B」「A 或 B」「如果 A 不行就 B」这类关系。只抄 T(k-1) 里的打算；更早思考里的计划，除非在 T(k-1) 里又说了一遍，否则不抄。前面说了、后面明确改掉的打算不抄。
- 思考里没说为什么这样搜，就写：思考未说明理由（这是你的说明，不放进「」）。

### targets（实际在追什么）

依据实际查询和调用前的上下文，写这次实际在追哪个需求、找什么对象，每个需求一条：
- need：编号；明确与已列需求无关写「需求外」，暂时说不清写「暂无法对应」。
- target：一句话，写出查询实际带着的候选或条件。查询带着临时假设或额外限定，就照实际写，不替 agent 修正，也不改回题目的说法。
- 不能用本次返回之后才出现的名字、数字或发现来写 target。

### evidence（搜索得到了什么）

读本次返回，记下和信息需求有关的事实、线索、反证，每条一项：
- doc：文档号。
- note：一句中文，写出真实的名字、数字和关系。实体之间的关系照原文写清：谁创立、谁拥有、谁执导、谁编剧、两个品牌背后是不是同一个人、谁是谁的什么人。主体、年份、数量、否定、先后不要改变含义。
- quote：从那篇文档里一字不差照抄支持 note 的原文，通常一句；关系跨句时可以连带相邻的句子。
- needs：关系到哪些需求（编号列表）。
- discussed：本次之后的思考 Tk 有没有提到这条（true/false）。

通常保留最关键的三条。下面这些不受三条的限制：影响认定、排除、转向的事实；和题目条件有关的数字、关系（比如销量、创始人、上映年份），哪怕 agent 没用；能推进还没解决的需求、但 agent 没讨论的线索。

再次返回的旧文档，只在这次思考第一次用上其中某条内容、或者某条内容和这次的查询直接相关时才记，note 前面注明「第N次调用的旧文档」。没记的文档不用写，程序会标成「未提取」，不会当作无关。

### read（怎样理解这次返回）

读 Tk。写成一段话，按思考里的先后顺序，写 agent 实际接受了什么、怀疑什么、排除了什么，判断或方向怎样变了。
- 每一句开头用【A】标出这句关系到的需求，涉及几个就写【A/B】，说不清就不标。
- 关键的判断附一句 Tk 原话，用「」照抄，最多两句；普通的步骤可以不附。
- 照原样保留确定程度：「可能」不是「认定」，「怀疑」不是「排除」。同一段思考里改了口，按先后都写出来。
- 方向变了就写变化本身，例如「放下 Sisley，转向 Mancera / Pierre Montale」。下一次具体怎么搜，写在下一行的 why，这里不写。
- agent 说「结果显示／文档提到 X」时照实写出来：能找到依据的，注明出自第几次调用；一时找不到的，写「尚未定位到依据」。不要写成没有依据，也不要判断它读错了。
- 材料并列写了 X 或 Y，agent 采用了 Y，就客观并列写出；agent 凭自己的知识下判断、并且自己说明了，就照它的说法写。
- 读到的材料和 agent 之前的判断不一致时，写出 agent 怎样处理；思考里没提到这处不一致，就写「思考未提到这处不同」。
- 思考只是把之前的分析或计划重说一遍、没有新的判断时，写「重复了之前的分析，没有新的判断」，不展开。
- Tk 为空，read 写：返回后没有思考。

### ending（结局）

读最后一段思考 Tn 和最终状态，写三件事：
- 正式交了什么；没有交卷就写没交卷，以及轨迹里能看出的原因（例如调用次数用完、生成中断），看不出就写「原因未明确」。
- 交卷或结束时 agent 对各需求最后的判断，以及依据出自第几次调用。
- 哪些需求到最后仍没有材料支持，缺的是什么。

## 必须守住的边界

- 不把猜测写成确认，不把怀疑写成排除，不把文档里出现的内容写成 agent 已经采用。
- 没有新文档不等于没有进展；找不到材料依据不等于读错。
- 「」只引 agent 的原话；文档原文放在 evidence 的 quote 里。
- 不用你自己的知识判断对错，不用后面才出现的信息解释前面的行为；没有后续思考就照实说，不补造。

## 示例（虚构，只示范格式）

题目：Which river flows through the birthplace of the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival?
信息需求：A 委约交响曲及首演指挥；B 指挥的出生地；C 流经出生地的河。
实际查询依次是：1「1972 harbor festival symphony premiere」；2「Jonas Berg conductor birthplace」；3「Jonas Berg biography」。

{"steps": [
  {"call": 1,
   "why": "题目要先查委约和首演者。「First I need to find which symphony was commissioned for the 1972 harbor festival and who premiered it.」",
   "targets": [{"need": "A", "target": "1972 年港口节委约的交响曲及首演者"}],
   "evidence": [{"doc": "301", "note": "Varnholm 为 1972 年港口节委约《海港交响曲》，由 Jonas Berg 首演", "quote": "The Harbor Symphony, commissioned by Varnholm for its 1972 harbor festival, was premiered by Jonas Berg.", "needs": ["A"], "discussed": true}],
   "read": "【A】认定指挥是 Jonas Berg。「The Harbor Symphony was premiered by Jonas Berg, so Berg is the conductor we need.」【B】转去追 Berg 的出生地。"},
  {"call": 2,
   "why": "A 已认定。「Next I'll look up where Jonas Berg was born.」",
   "targets": [{"need": "B", "target": "Jonas Berg 的出生地"}],
   "evidence": [{"doc": "415", "note": "Berg 生于 Kolby", "quote": "Jonas Berg was born in Kolby.", "needs": ["B"], "discussed": true},
                {"doc": "415", "note": "Kolby 位于 Liss 河畔", "quote": "Kolby lies on the banks of the Liss.", "needs": ["C"], "discussed": false}],
   "read": "【B】认定出生地是 Kolby。【C】说 Kolby 在 Varn 河畔，暂时倾向 Varn；Varn 尚未定位到依据，同一篇写的是 Liss，思考未提到这处不同。「Kolby lies on the Varn river, so the answer is probably the Varn.」"},
  {"call": 3,
   "why": "要核实 Varn。「I'll check whether the Varn river flows through Kolby.」",
   "targets": [{"need": "C", "target": "Jonas Berg 的生平"}],
   "evidence": [],
   "read": "【C】传记没有提到河流，agent 认为之前的片段可能不完整，仍保留 Varn。「The biography does not mention a river, but the earlier snippet may have been incomplete, so I will keep the Varn.」"}],
 "ending": "交卷 Varn。最后的判断：A 是 Jonas Berg（第 1 次调用），B 是 Kolby（第 2 次调用），C 是 Varn。C 到最后没有材料支持 Varn，第 2 次调用返回的文档写的是 Liss。"}

## 输出

只输出一个严格合法的 JSON，不加多余文字。用中文写，引文、原文和专名保留原文：

{"steps": [{"call": 1, "why": "", "targets": [{"need": "", "target": ""}], "evidence": [{"doc": "", "note": "", "quote": "", "needs": [], "discussed": true}], "read": ""}], "ending": ""}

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
    path = os.path.join(HERE, 'PROMPT_NARR_V4.json')
    json.dump({'system': SYSTEM, 'user': USER,
               'revision': 'narr v4 (2026-12-01, design): v2 extraction quality + v3-lite four-column structure; each piece of information written once (plan in why only, facts in evidence only, judgments in read only); why quotes final effective plan from T(k-1) only; read is one paragraph with 【need】 tags (no per-item records); evidence keeps entity relations and question-relevant numbers even if unused; non-extracted docs rendered as 未提取; repeated reasoning stated plainly; conflicts with earlier stance described neutrally; ending records status, last stances, remaining gaps'},
              open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    p = json.load(open(path, encoding='utf-8'))['system']
    i, j = p.index('{"steps": [\n  {"call": 1,'), p.index('## 输出')
    json.loads(p[i:j].strip())
    print('PROMPT_NARR_V4.json', hashlib.sha256(open(path, 'rb').read()).hexdigest(), len(SYSTEM), 'chars; example JSON ok')
