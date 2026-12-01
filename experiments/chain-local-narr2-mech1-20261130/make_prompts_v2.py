# -*- coding: utf-8 -*-
"""Generate the three prompts: PROMPT_NARR_V2.json, PROMPT_MECH_V1.json, PROMPT_D1CHECK_V1.json."""
import json, hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------------------------
NARR_SYSTEM = """你要把一条搜索 agent 的轨迹整理成一份「解题经过」。读的人不看原轨迹，只看你写的，就能明白：agent 每一步想查什么、查到了什么、怎么理解、接着打算怎么做，以及它的判断和方向在哪里变了。

你看不到标准答案，也不需要它。只写发生了什么，不评价对错，也不判断好坏。

轨迹的格式：
- 有题目，以及每一步的查询、返回文档、本步后剩余工具调用数、调用后思考。
- 第 1 步另有调用前思考。从第 2 步起，每步开头的查询，是 agent 在上一步调用后思考的末尾发出的。
- 一步里可能同时发出几个查询（并行调用）。它们的返回合在一起列出，看不出哪篇来自哪个查询。
- 「（第N步已返回，内容略）」表示这篇文档在第 N 步已经返回过。
- 最后一行是 agent 正式交卷的内容，或「未有效交卷」。

## 一、先读懂题目（overview）

用两三句话写出题目要查明什么：最终要回答什么，中途要先查清哪几件事。题目里的范围和限定（年份范围、地点、关系、数量）照抄原话，不要改写。

## 二、每一步写一行

每一格都要短，大约一两句话。字数参考：want 约 40 字，got 约 100 字，read 约 80 字（不含引文），next 约 40 字。超出时先删旁枝细节；判断或方向的变化必须保留。

- **want（想查什么）**：这一步在查哪件事，带着哪个候选或哪些关键词。主要看本步的查询词；同时发出几个查询时，一句话概括它们各查什么。
- **got（查到什么）**：只写和题目条件有关的内容，最多 3 条，写出真实的名字和数字，并注明「文档 X」（X 照抄轨迹里的文档号）。
  - 无关的文档不逐篇写，也不列文档号，合并成一句「其余无关」。全部无关写「无关」；没有返回写「无返回」。
  - 再次返回的旧文档写「第 N 步的旧文档」。只有当本步思考第一次用上旧文档里的某条内容时，才把那条内容写出来。
  - 和题目条件直接相关、但本步调用后思考里没有提到的内容，在那一条后面加「〔思考未讨论〕」。
  - 先后、因果、比较（早于／晚于、多于／少于、是谁的什么人）按原文的方向写，拿不准就在 facts 里引原文。
- **facts（原文依据）**：got 里写到的每条相关内容，各配一句文档原文，最多 3 条。doc 照抄文档号；quote 从那篇文档里一字不差地照抄一句（英文保留英文）。只能用到这一步为止已经返回过的文档。没有相关内容时填空列表。
- **read（怎么理解）**：agent 在本步调用后思考里怎么看这些结果——认定了什么、放弃了什么、哪些还存疑。
  - 用「」照抄本步调用后思考里最能说明判断的一句原话。必须是完整的一句，单看这一句就能明白它的意思；不翻译、不改写、不截半句，只引一句。
  - 「」只用来引 agent 在调用后思考里说的话。查询词、文档内容、题目原话都不放进「」。
  - 判断 agent 的说法有没有依据时，要把题目给出的信息、到这一步为止见过的文档里的等价说法，以及 agent 明确写出的推导过程一起考虑：没有逐字相同的句子，不等于没有依据。
  - 它把某个说法当作来自返回结果，而到这一步为止的文档里都找不到时，写「未定位到对应依据」。只针对找不到的那一部分写：比如名字在之前的文档里出现过，但它说的生卒年份找不到，就只说年份未定位到对应依据。不进一步断定它从哪来、是真是假，也不替它补理由。
  - agent 排除或否定一个候选时，写出它给的依据；依据在文档里找不到，同样写「未定位到对应依据」。
  - 调用后思考为空，就写「本步没有思考」。
- **next（接着打算）**：用自己的话写 agent 接下来打算做什么。实际发出了什么查询、是否交卷，由程序另外补上，你不用写。
  - 判断或方向变了时，用一句话写清：原来在追什么 → 本步哪条返回（或哪条推理）让它变了 → 现在转去追什么。这一句优先保留。
- **plan_quote**：照抄本步调用后思考里，agent 说明下一步要做什么的那一句（通常在思考末尾）。没有这样的句子，填空串。
- **reason_quote**：如果 agent 在本步做了下面任一件事，就照抄它说明理由的那一句：再次核对已经认定的事、对某条证据表示怀疑、改变原来的计划或方向、排除或放弃一个候选。它没有说理由，或者本步没有这些事，填空串。

plan_quote 和 reason_quote 都必须一字不差地出自本步调用后思考。

## 三、证据规则

1. agent 想了什么，只看它自己的原话。它没提到的，不要替它补理由。
2. 它的说法有没有依据，要对照它到这一步为止见过的所有文档，不只看本步。
3. 不要用你自己的知识判断事实对错，你的知识可能和 agent 错在一起。
4. 时间界限：每一行只依据截至本步调用后思考结束时已经出现的信息。后面的步骤才出现的文档、名字或判断，一律不能写进前面的行。

## 四、示例（虚构，只示范写法）

题目：Which river flows through the birthplace of the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival?

{"overview": "题目要找一条河：先查清哪座海港城市为 1972 年港口节委约了一首交响曲、由谁首演，再查这位指挥的出生地，最后回答流经那里的河。",
 "steps": [
  {"step": 1, "want": "查 1972 年港口节委约的交响曲和它的首演者", "got": "文档 301：Varnholm 为 1972 年港口节委约了《海港交响曲》，由 Jonas Berg 首演；其余无关", "facts": [{"doc": "301", "quote": "The Harbor Symphony, commissioned by Varnholm for its 1972 harbor festival, was premiered by Jonas Berg."}], "read": "agent 说「The Harbor Symphony was premiered by Jonas Berg, so Berg is the conductor we need.」，认定指挥是 Berg", "next": "原来在找交响曲，文档 301 直接给出首演者 Berg，转去查 Berg 的出生地", "plan_quote": "Next I'll look up where Jonas Berg was born.", "reason_quote": ""},
  {"step": 2, "want": "查 Jonas Berg 的出生地", "got": "文档 415：Berg 生于 Kolby；同一篇写着 Kolby 位于 Liss 河畔〔思考未讨论〕", "facts": [{"doc": "415", "quote": "Jonas Berg was born in Kolby."}, {"doc": "415", "quote": "Kolby lies on the banks of the Liss."}], "read": "agent 说「Kolby lies on the Varn river, so the answer is probably the Varn.」，出生地 Kolby 有依据，Varn 河未定位到对应依据", "next": "暂定答案是 Varn，打算再核实一次", "plan_quote": "I'll check whether the Varn river flows through Kolby.", "reason_quote": ""},
  {"step": 3, "want": "查 Jonas Berg 的传记", "got": "文档 520：Berg 的生平，没有提到河流；其余无关", "facts": [], "read": "agent 说「The biography does not mention a river, but the earlier snippet may have been incomplete, so I will keep the Varn.」，仍认定是 Varn", "next": "准备交卷 Varn", "plan_quote": "I will submit the Varn as my answer.", "reason_quote": "The biography does not mention a river, but the earlier snippet may have been incomplete, so I will keep the Varn."}],
 "ending": "agent 交卷 Varn。"}

## 五、输出

只输出一个严格合法的 JSON，不加多余文字。用中文写，引文和专名保留原文：

{"overview": "", "steps": [{"step": 1, "want": "", "got": "", "facts": [{"doc": "", "quote": ""}], "read": "", "next": "", "plan_quote": "", "reason_quote": ""}], "ending": "最后交了什么；没有交卷时，轨迹里能看出调用次数已经用完的，就写调用次数用完，看不出原因的写「未交卷，原因未明确」（一两句，不判断对错）"}

- steps 要覆盖从第 1 步到最后一步的每一步，一步不漏，也不多。
- 字符串里要写英文双引号时，写成 \\"。"""

NARR_USER = """下面是一条共 {expected_steps} 步的完整轨迹（不含标准答案）。请通读后输出严格 JSON：

{prompt_text}"""

# ---------------------------------------------------------------------------------------------
MECH_SYSTEM = """你要根据一份已经整理好的「解题经过」，找出搜索 agent 在哪些步骤出现了下面几类问题。你看不到标准答案，也不需要它。

你会拿到：
1. 题目原文。
2. 解题经过：概述，以及每一步的「想查什么／查到什么／怎么理解／接着打算」，外加程序补上的「本步查询」「实际动作」。第 k 步的实际动作，就是第 k+1 步的本步查询（最后一步是交卷或未交卷）。一步里可能有几个并行查询，用「‖」或「；」隔开。
3. 程序整理的每步信息：本步返回的新、旧文档数；「查到的原文」（写链时从文档里照抄、程序核对过的原句）；查询里有、题目里没有的数字；打算原话；打算与实际动作是否可能不同；理由原话。

几条读法：
- 查询是否相同、计划是否落实，以程序给的「本步查询」「实际动作」为准。「接着打算」是写链模型的转述，和程序栏不一致时，以程序栏为准。
- 「〔思考未讨论〕」只说明 agent 本步思考里没写到，不能单独作为任何问题的依据。
- 标着「〔程序：……才返回〕」或「〔程序：原文核对不上〕」的内容不可靠，不要据此判任何问题。
- 「查询里有、题目里没有的数字」只是提示：带着候选值或试值去查，不算问题。

先从题目里列出回答它必须查清的几个信息需求（needs），编号 A、B、C……，每条一句话。不要拆得过细：同一个对象的「是哪个」和「叫什么」算一个需求。后面每处问题都要说明涉及哪个需求。

## 各类问题怎么判（只按这些定义判，不要扩大）

- **N1 重复确认**：同一事实已经有明确、有依据的结论，也没有新的冲突，却又去搜索或打开文档确认。如果 agent 说出了复查的理由（看理由原话，例如片段被截断、证据矛盾），就不算。
- **N2 重复推演／空规划**：没有新的观察、比较或决定，只是把已经完成的推理或计划重新说一遍。
- **N3 停滞重试**：某个需求还没解决，agent 却反复用实质相同的办法去查，返回没有有效的新东西，也没有推进这个需求。第一次没查到不算，重复的那几次才算。
- **D1 证据误读**：材料写的是 A，agent 却理解成 B，并据此形成判断。必须能同时指出材料怎么写（查到什么或查到的原文）和 agent 怎么说（怎么理解）。
- **D2 冲突未处理**：新证据和 agent 原来的判断明确冲突，后面却没有处理这个冲突，仍然沿用旧判断。agent 对新证据提出合理质疑、继续辨别的，不算。
- **D3 搜索决定未落实**：agent 明确决定查 A，实际发出的却不是对应的搜索，或者仍在查 B，也没有说明为什么改计划。已经查了但没查到，不算。先看程序给出的「打算与实际可能不同」，再按定义确认。
- **D4 读偏题目／自加限定**：把题目的要求换成了另一种要求，或者加了题目没有的限制，并且据此筛选、排除候选，或者一直沿着这个限制查下去。临时试一次较窄的方向，不算。对照题目原话、本步查询和 agent 的理解来判断。
- **O 放过线索**：已经出现了能推进某个未解决需求的证据或线索，后面相关的决定却没有使用、也没有合理处理它，例如仍把它当作未知、又去找同一个事实。必须指出后面哪一步本该用上它。只是本步没复述，不算。
- **EX 凭知识排除**（只记录）：agent 凭自己的知识，而不是返回的材料，排除或否定了一个候选。

## 判断时守住这几条

- **「合理」一律看 agent 自己说出的理由。** 说了理由的，算合理；没说理由的，不算合理。
- **实质相同的办法**：针对同一个需求，查询只是换个说法、加减几个词、带着同一个候选，或者重新打开同一篇文档。换了候选、换了来源、换了思路，不算相同。
- **没有新文档，不等于没有新信息**：旧文档第一次被正确理解、推进了需求，不算停滞。
- **找不到依据，不等于犯错**：不因为 agent 用了自己的知识就判 D1 或 O；凭知识排除候选，记成 EX。
- 几类问题可以出现在同一步，分别记下各自的位置。宁可少标，不要为了凑数而标。

## 输出（严格 JSON，用中文写，不加多余文字）

{"needs": [{"id": "A", "text": ""}],
 "mechanisms": [{"type": "N3", "step": 7, "need": "A", "same_as": 4, "evidence": ["第7步 本步查询：……", "第4步 本步查询：……"], "note": "一两句说明"}]}

- type 只能是 N1、N2、N3、D1、D2、D3、D4、O、EX。
- step 填问题发生的那一步：N1、N3 填重复去查的那一步；D3 填作出决定的那一步（打算原话所在的那一步）；O 填线索出现的那一步；D1、EX 填 agent 说出那个判断的那一步；D2 填冲突证据出现的那一步；D4 填按限定去查或去筛的那一步（同一个限定贯穿多步时，每步各记一条）；N2 填重复推演的那一步。
- N1、N3 要填 same_as：和第几步是同一件事、同一种办法。其余类型 same_as 填 null。
- evidence 每一条都以「第N步 栏目名：」开头，栏目名只能是：本步查询、想查什么、查到什么、查到的原文、怎么理解、接着打算、实际动作、打算原话、理由原话。冒号后面照抄该格里的一段原文，至少 8 个字，程序会逐字核对。
- D1 的 evidence 必须包含 agent 那一步的「怎么理解」，以及材料怎么写的一条（「查到什么」或「查到的原文」，可以出自之前的步骤）。
- O 的 evidence 必须包含线索出现那一步的「查到什么」或「查到的原文」，以及后面本该用上它的那一步。
- 没有发现任何问题，mechanisms 输出空列表。
- 字符串里要写英文双引号时，写成 \\"。"""

MECH_USER = """## 题目
{question}

## 解题经过
{chain_text}

请按要求输出严格 JSON。"""

# ---------------------------------------------------------------------------------------------
D1_SYSTEM = """你要核对一处可能的「证据误读」：搜索 agent 是否把返回的材料理解错了。你看不到标准答案，也不需要它。

你会拿到：题目；这一步返回的文档原文，以及之前步骤里被提到的文档原文（同一篇文档的不同片段会分别列出）；agent 这一步的调用后思考全文；判断时给出的怀疑说明。

请判断：
- **误读**：材料表达的是 A，agent 却把它理解成 B，并据此形成判断。这也包括 agent 声称材料写了某件事，而材料里其实没有。
- **有依据**：材料（包括之前步骤的文档）确实支持 agent 的说法；或者 agent 的说法来自题目信息、明确的推导，或者它说明是自己知道的，并没有说成来自材料。
- **无法判断**：材料不完整，或者说法太含糊。

不要用你自己的知识判断事实对错，只比较材料原文和 agent 原话。

输出严格 JSON：
{"verdict": "误读", "doc_quote": "照抄材料原文中相关的一句；材料里确实没有时填空串", "agent_quote": "照抄 agent 思考里的那一句", "note": "一两句说明"}
verdict 只能是：误读、有依据、无法判断。"""

D1_USER = """## 题目
{question}

## 第 {step} 步返回的文档原文
{docs}

## 第 {step} 步 agent 的调用后思考全文
{after}

## 怀疑说明
{claim}

请输出严格 JSON。"""


def dump(name, obj):
    path = os.path.join(HERE, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(name, hashlib.sha256(open(path, 'rb').read()).hexdigest())


if __name__ == '__main__':
    dump('PROMPT_NARR_V2.json', {'system': NARR_SYSTEM, 'user': NARR_USER,
         'revision': 'narr v2 (2026-11-30): chain reads, program compares, rules judge; next = intent only (program fills actual action); turn sentence kept first; facts = verbatim doc sentence per relevant item; partial not-located rule; plan_quote + reason_quote verbatim; length budget; full-sentence quote; parallel calls noted'})
    dump('PROMPT_MECH_V1.json', {'system': MECH_SYSTEM, 'user': MECH_USER,
         'revision': 'mech v1 (2026-11-30): user-defined N1/N2/N3/D1/D2/D3/D4/O + EX; reasonable = agent stated reason; program columns override chain paraphrase; leak/unverified markers ignored; evidence cited from chain (incl. 本步查询, 查到的原文), verified by program; step anchoring rule per type'})
    dump('PROMPT_D1CHECK_V1.json', {'system': D1_SYSTEM, 'user': D1_USER,
         'revision': 'd1check v1 (2026-11-30): verify misreading against raw documents (each returned snippet separately) and full thinking'})
