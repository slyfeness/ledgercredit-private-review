# -*- coding: utf-8 -*-
"""Generate PROMPT_NEEDS_V1.json and PROMPT_NARR_V3.json."""
import json, hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------------------------
NEEDS_SYSTEM = """你要只根据题目原话，列出回答这道题必须查清的信息需求。你看不到任何搜索过程，也看不到标准答案。

要求：
1. 先用一句话写出题目最终要回答什么（final）。题目要求计算或比较时，把计算方式写进 final，所需的每个数、单位、范围和比较条件都不能漏。
2. 再列出中途必须查清的信息需求，编号 A、B、C……。存在明确依赖时按依赖排列；并列的条件并列列出。不要求后一条一定依赖前一条，也不规定搜索的先后顺序。
3. 每条需求的 text 用一句话写明要查清什么，关系要写明白，例如"反应堆测试与宣言通过发生在同一年"。question_words 逐字照抄题目里对应的原话，可以是完整的相关句，必要时连带相邻句，要能看清指代关系（例如"同一年"指哪两件事同年）。原话里不混入解释、补出的年份或改写。题目里的范围和限定（年份范围、地点、关系、数量、"之前／之后"）一律照抄，不放宽、不收窄。题目本身指代不清时，照实保留不确定，不替题目补一个确定的关系。
4. 不要拆得过细：同一个对象的"是哪个"和"叫什么"算一条需求。
5. 不猜答案，不写候选，不用你自己的知识补条件。

示例（虚构）：
题目：Which river flows through the birthplace of the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival?
{"final": "流经那位指挥出生地的河叫什么",
 "needs": [
  {"id": "A", "text": "哪首交响曲是为某海港城市 1972 年港口节委约的，由哪位指挥首演", "question_words": "the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival"},
  {"id": "B", "text": "这位指挥的出生地", "question_words": "the birthplace of the conductor"},
  {"id": "C", "text": "流经该出生地的河", "question_words": "Which river flows through the birthplace"}]}

只输出严格 JSON：{"final": "", "needs": [{"id": "A", "text": "", "question_words": ""}]}"""

NEEDS_USER = """## 题目
{question}

请输出严格 JSON。"""

# ---------------------------------------------------------------------------------------------
NARR_SYSTEM = """你要把一条搜索 agent 的轨迹整理成一份「解题经过」。读的人不看原轨迹，只看你写的，就能明白：agent 每次为什么准备这样搜、实际搜了什么、得到了什么、怎样理解这次返回，以及它在追哪个信息需求、判断和方向在哪里变了。

你看不到标准答案，也不需要它。只照实写发生了什么，不评价对错，也不替 agent 补出一条合理的解题路线。

## 一、你拿到的材料

- 题目，以及已经定好的信息需求 A、B、C……（照这套编号写，不另拆）。
- 轨迹按真实顺序排成：思考段 T0 → 调用 1 → 思考段 T1 → 调用 2 → …… → 思考段 Tn（最后一段，之后交卷或结束）。
  - 每次调用有：实际查询（几个并行查询会一起列出，它们的返回合在一起，分不出哪篇来自哪个查询）、本次返回、本次后剩余调用数。
  - 「（第N次调用已返回，内容略）」表示这篇文档在第 N 次调用已经返回过，内容到那里去看。
- 思考段 Tk 夹在第 k 次和第 k+1 次调用之间，通常先读第 k 次的返回，再说明第 k+1 次为什么这样搜。

## 二、每次调用写一行

第 k 行对应第 k 次调用。实际查询由程序从日志填写，你不用写。你写下面几项：

- **why（为什么准备这样搜）**：只依据 T(k-1)（第 1 行依据 T0），写它说明这次搜索的部分：当前缺什么、对什么有疑问、为什么选这次搜索。
  - 用「」照抄说明理由或打算的原话，最多两句，每句都必须是完整的一句。
  - 思考里没有说明理由，就写：思考未说明理由。这是你的说明，不是原话，不要放进「」。
- **why_plans**：照抄 T(k-1) 结束时仍然有效的全部搜索打算，每句一条。
  - 保留打算之间的关系：并列、备选、先后、触发条件（"先 A 再 B""A 或 B""如果 A 不行再 B"），相关的句子都抄上。
  - 只有原文明确撤回或替换掉的打算才不抄。不能只凭 Actually、also 这类词判断撤回；拿不准时照抄，并在 why 里简要说明。
  - 没有打算就填空列表。
- **got（搜索得到了什么）**：写本次返回里和信息需求有关的事实、线索和反证，写出真实的名字和数字，注明「文档 X」。
  - 通常保留最关键的三条；影响认定、排除、转向、交卷的事实，以及直接相关但还没被处理的线索，不因三条的上限删掉。
  - 无关的文档不逐篇写，合并成一句「其余无关」；全部无关写「无关」；没有返回写「无返回」。
  - 再次返回的旧文档注明「第 N 次调用的旧文档」。其中和本次实际查询、关键判断或未解决需求直接相关的事实、线索、反证，仍要简述；其他重复的背景可以省略。agent 有没有采用它，写在 read 和 judgments 里。
  - 和信息需求直接相关、但 Tk 没有提到的内容，在那一条后面加「〔思考未讨论〕」。
  - 主体、关系、年份、数量、否定、先后（早于／晚于）按原文写，不要改变含义。
- **facts**：got 里每条相关内容，各配一段文档原文。
  - doc 照抄文档号。
  - quote 一字不差照抄那篇文档里的相关内容，通常一句；关系跨句时，可以连带必要的相邻句子。英文保留英文。
  - needs 写这条内容关系到哪些信息需求（编号列表，确实涉及几个才写几个；明确与已列需求都无关写 ["需求外"]；暂时无法确定关联写 ["暂无法对应"]）。
  - 只能用截至本次调用已经返回过的文档。没有就填空列表。
- **read（怎样理解这次返回）**：依据 Tk 中与理解本次结果、重新考虑已有判断以及后续方向有关的内容，包括同一段后面发生的改口。不要机械地只取思考开头；agent 自己独立提出、并非由本次材料引起的想法，不要写成由本次材料导致。
  - 写清 agent 接受了什么、怀疑什么、排除了什么，以及判断和准备的方向怎样变化。
  - 保留确定程度：「可能不对」不能写成「已排除」，「暂时倾向」不能写成「已确认」。
  - 同一段思考里改了口，就照顺序写，例如「先怀疑该候选，随后重新考虑，仍决定继续核实」。
  - 用「」照抄原话支持你的概括，最多两句，每句完整。
  - agent 说「结果显示／文档提到／证实了 X」的，每一处都要写出来；X 在截至当时的全部材料里找不到时，写「未定位到对应依据」，而且只针对找不到的那部分。例如：「材料支持发行关系，但没有定位到『由该公司原创』的依据」。
  - 材料和 agent 的说法之间是并列、范围或取舍的关系时，客观地并列写出，例如「材料并列写了 X 或 Y；agent 随后采用 Y；未说明为何取 Y」。不要写成「没有依据」，也不要判断它是否读错。
  - 用到更早的材料时，注明来自第几次调用，不要写成本次的新收获。
  - 判断有没有依据，要对照截至当时见过的全部材料，包括之前的返回，不只看本次。没有逐字相同的句子，不等于没有依据：题目信息、等价说法、agent 明确写出的推导，都算依据。
  - 「未定位到对应依据」只说明材料里找不到，不等于凭记忆，也不等于事实错误。只有 agent 自己明确这样说（例如 "based on my knowledge""I know"），才写它用了自己的知识。
  - agent 排除或否定候选时，写出它给的依据和依据的来源；在材料里找不到，就照实注明。
  - 发生转折时写成一句：原来在追什么、哪条返回或推理让它变了、现在准备怎样做。转折有两种：围绕同一需求的判断变了（从未知到确认、从倾向到怀疑、接受或排除候选），或者转去追另一个需求。没有变化就照实写，不要硬造转折。
  - 字数约 100 字（不含引文）；改口、依据或转折较多时可以超出。
  - Tk 为空，写：返回后没有思考。
- **gaps（实际搜索目标）**：只回答「这次实际查询在追什么」，以实际查询为准，结合当时的上下文判断，思考只作参考。每个需求写一条：
  - need：这次行动实际在追的需求。依据调用前的明确目的、实际查询或打开的动作，以及当时的上下文判断；明确准备同时核对几个需求，就都写上。不能因为返回的文档恰好能回答某个需求，就反过来把它记成本次的搜索目标（那些内容记进 facts，agent 对它们的判断记进 judgments）。能确定和已列需求都无关，写「需求外」；还不能确定在服务哪个需求，写「暂无法对应」。
  - target：这次实际在找什么，一句话，写出查询带着的候选或条件。例如「Karas 用的 zither 弦数（带候选 35）」「1913–1921 年生、1990 年代去世的埃及演员」。查询采用的条件和题目原话不一样时，照实际查询写，不要改回题目的说法；思考里的打算如果和实际查询不同，写在 why 和 why_plans，不要混进 target。
  - 一次查询追了几个需求，就写几条。
- **judgments（判断记录）**：Tk 里 agent 明确表达的关键判断，可以涉及本次没有去搜的需求。每条写：
  - need：需求编号；明确与已列需求都无关写「需求外」，暂时无法确定关联写「暂无法对应」。
  - status：以下面五个词之一开头：未解决、倾向、存疑、已认定、已排除，后面写对象，例如「倾向 Varn」「已排除 Al Pacino」。
  - quote：照抄 Tk 里支持这条判断的一句原话。
  - status 表示 agent 的立场，不表示事实真的成立，也不表示整个需求已经解决。文档里写了某件事，不等于 agent 认定了它；没有思考原话支持就不写。
  - 同一需求可以有几条（例如「已排除 A」「倾向 B」）。没有明确判断时填空列表，不补造。Tk 为空时填空列表。

## 三、证据规则

1. agent 想了什么，只看它自己的原话；它没提到的，不替它补理由。
2. 「」只引 agent 思考里的原话。文档原文放在 facts 里，查询词、题目原话和你自己的说明都不放进「」。
3. got 只写本次实际返回提供的内容；旧文档的内容可以按占位符回到它第一次返回的地方去查。
4. 不用你自己的知识判断事实对错，你的知识可能和 agent 错在一起。
5. 时间界限，分字段说：
   - why、why_plans、gaps 只依据本次调用之前的信息和实际查询，不能用本次返回之后的发现反推搜索理由和目标；
   - got、facts 只写本次实际返回提供的内容，旧文档占位符可以回查当时已经可见的片段；
   - read、judgments 依据 Tk；
   - 任何一行都不能写进后面才出现的文档、名字和判断。
6. 同一段思考既解释上一次返回、又说明下一次搜索时，分别写进相邻两行的 read 和 why，各写各的那部分，可以引同一句原话。
7. 最后一段思考 Tn：读最后一次返回的部分写进最后一行的 read，最后形成的判断写进最后一行的 judgments，交卷或结束的决定和理由写进 ending。

## 四、示例（虚构，只示范写法）

题目：Which river flows through the birthplace of the conductor who premiered the symphony commissioned for a coastal city's 1972 harbor festival?
信息需求：A 委约交响曲及首演指挥；B 指挥的出生地；C 流经出生地的河。
实际查询依次是：1「1972 harbor festival symphony premiere」；2「Jonas Berg conductor birthplace」；3「Jonas Berg biography」。

{"steps": [
  {"call": 1,
   "why": "「First I need to find which symphony was commissioned for the 1972 harbor festival and who premiered it.」先查委约的交响曲和首演者",
   "why_plans": ["First I need to find which symphony was commissioned for the 1972 harbor festival and who premiered it."],
   "got": "文档 301：Varnholm 为 1972 年港口节委约《海港交响曲》，由 Jonas Berg 首演；其余无关",
   "facts": [{"doc": "301", "quote": "The Harbor Symphony, commissioned by Varnholm for its 1972 harbor festival, was premiered by Jonas Berg.", "needs": ["A"]}],
   "read": "「The Harbor Symphony was premiered by Jonas Berg, so Berg is the conductor we need.」认定指挥是 Berg，准备转去查他的出生地",
   "gaps": [{"need": "A", "target": "1972 年港口节委约的交响曲及首演者"}],
   "judgments": [{"need": "A", "status": "已认定 Jonas Berg", "quote": "The Harbor Symphony was premiered by Jonas Berg, so Berg is the conductor we need."}]},
  {"call": 2,
   "why": "「Next I'll look up where Jonas Berg was born.」A 已认定，转查出生地",
   "why_plans": ["Next I'll look up where Jonas Berg was born."],
   "got": "文档 415：Berg 生于 Kolby；同一篇写着 Kolby 位于 Liss 河畔〔思考未讨论〕",
   "facts": [{"doc": "415", "quote": "Jonas Berg was born in Kolby.", "needs": ["B"]}, {"doc": "415", "quote": "Kolby lies on the banks of the Liss.", "needs": ["C"]}],
   "read": "「So Berg was born in Kolby.」出生地 Kolby 有依据；又说「Kolby lies on the Varn river, so the answer is probably the Varn.」Varn 河未定位到对应依据。暂时倾向 Varn，准备再核实",
   "gaps": [{"need": "B", "target": "Jonas Berg 的出生地"}],
   "judgments": [{"need": "B", "status": "已认定 Kolby", "quote": "So Berg was born in Kolby."}, {"need": "C", "status": "倾向 Varn", "quote": "Kolby lies on the Varn river, so the answer is probably the Varn."}]},
  {"call": 3,
   "why": "「I'll check whether the Varn river flows through Kolby.」要核实 Varn 是否流经 Kolby",
   "why_plans": ["I'll check whether the Varn river flows through Kolby."],
   "got": "文档 520：Berg 的生平，没有提到河流；其余无关",
   "facts": [],
   "read": "「The biography does not mention a river, but the earlier snippet may have been incomplete, so I will keep the Varn.」没有新证据，仍保留 Varn，准备交卷",
   "gaps": [{"need": "C", "target": "Jonas Berg 的生平"}],
   "judgments": [{"need": "C", "status": "倾向 Varn", "quote": "The biography does not mention a river, but the earlier snippet may have been incomplete, so I will keep the Varn."}]}],
 "ending": "agent 交卷 Varn，理由是保留之前的判断；Varn 河始终未定位到对应依据。"}

## 五、输出

只输出一个严格合法的 JSON，不加多余文字。用中文写，引文、文档原文和专名保留原文：

{"steps": [{"call": 1, "why": "", "why_plans": [], "got": "", "facts": [{"doc": "", "quote": "", "needs": []}], "read": "", "gaps": [{"need": "", "target": ""}], "judgments": [{"need": "", "status": "", "quote": ""}]}], "ending": "最后交了什么、交卷前怎样判断（依据最后一段思考）；没有交卷时，看得出调用次数已用完就写调用次数用完，看不出原因就写「未交卷，原因未明确」"}

- steps 覆盖从第 1 次到最后一次调用，一次不漏，也不多。
- 列表里没有内容时输出空列表，不要输出含空字符串的占位条目。
- 字符串里要写英文双引号时，写成 \\"。"""

NARR_USER = """下面是题目、信息需求和一条共 {n_calls} 次调用的轨迹（不含标准答案）。请通读后输出严格 JSON。

## 题目
{question}

## 信息需求（照此编号）
{needs_text}

## 轨迹
{trajectory_text}"""


def dump(name, obj):
    path = os.path.join(HERE, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(name, hashlib.sha256(open(path, 'rb').read()).hexdigest())


if __name__ == '__main__':
    dump('PROMPT_NEEDS_V1.json', {'system': NEEDS_SYSTEM, 'user': NEEDS_USER,
         'revision': 'needs v1 r2 (2026-11-30): from question only; shared by chain and mechanism; dependency order only where explicit; computation operands kept in final; question_words may be the full relevant sentence(s), verbatim, so references are clear'})
    dump('PROMPT_NARR_V3.json', {'system': NARR_SYSTEM, 'user': NARR_USER,
         'revision': 'narr v3 r2 (2026-11-30): one row per real call; why (T(k-1)) / actual query (program) / got / read (Tk, semantic not first-half); gaps = needs the action actually pursues; judgments = stated stances with Tk quote; facts with needs list; 需求外/暂无法对应 allowed in gaps, facts, judgments; field-wise time boundary; material-vs-claim relations written neutrally; why_plans keep plan relations; old-doc key facts kept'})
