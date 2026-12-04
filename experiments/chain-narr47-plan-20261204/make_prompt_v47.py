"""Build PROMPT_V47_SYSTEM.md and PROMPT_NARR_V47.json.

v4.7 = the frozen v4.6 system prompt (PROMPT_V46_SYSTEM.md and PROMPT_NARR_V46.json, byte-identical copies) with exactly the replacements /
additions of the v4.7 spec (sections 3.1-3.4, text verbatim), except that six examples which mirrored the diagnostic samples
(13 / 18 / 19) were replaced by neutral ones at the user's request (2026-12-04), and so was the section-7 example inherited from v4.6
(SECTION7); each keeps the same teaching point. The user template and the JSON schema are unchanged.
Every replacement asserts that its anchor occurs exactly once, so the patch cannot silently drift.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

# 3.4  append to section 2 (why)
WHY_ANCHOR = "plan_quote 保留必要的调用前思考原文。\n"
WHY_ADD = """
plan_quote 只摘录实际调用前思考中存在的原文片段。

选择能够支持本次搜索理由和最终有效计划的关键片段即可，不必穷举所有备选计划。

不要将原文翻译、改写或拼接后放入 plan_quote。

不要将实际查询中额外出现的对象或限定反向写入调用前计划。
"""

# 3.1  replace section 4 (evidence) entirely
EVIDENCE_NEW = """### 4. evidence：搜索得到了什么

只从本次实际返回的材料中，提取对解决原题具有具体价值的信息。

值得保留的信息包括：

1. 能够直接回答某项信息需求的事实。
2. 能够帮助建立人物、对象、事件之间关系的材料。
3. 能够帮助识别、缩小或排除真实候选的事实与反证。
4. 对已有候选具有重要限制作用的时间、数量、否定、属性及关系。
5. 能够帮助后续检索的具体线索，例如人物别名、亲属姓名、相关机构、书名、文献名称、作者、作品名称或其他具有明确指向的信息。

判断信息价值时，以原题、信息需求以及本次搜索目标为参照。

不要仅因为文档包含相似关键词，就将它视为有效证据。

如果某篇材料只是偶然包含相似姓名、年份、职业、地点或关键词，与原题所寻找的对象及关系没有具体联系，不为其建立证据记录。

注意区分：

- 某个真实候选毕业于医学院，而题目要求其毕业于建筑学院：这是能够排除候选的有效反证。
- 搜索设计某座吊桥的工程师时，返回一位仅因姓氏相同而出现的赛艇运动员：这是无关材料，不需要记录。

如果本次返回没有值得保留的信息，evidence 输出空列表。

不需要逐篇解释无关文档为什么无关，程序已经保存全部返回文档。

不论 Agent 是否注意到、采用或理解了某条有价值的信息，都应忠实提取该信息。

对于同一文档、同一对象下紧密相关的事实，自然组织成一组完整信息，保留其中的重要关系和具体名称，不机械拆分。

例如，材料同时记载某位工程师的出生地、合伙人姓名、合伙人创办的事务所及事务所成立时间，应保留这些信息之间的关系，不能只提取出生地而遗漏其他具有检索价值的内容。

如果一篇相关历史材料提供了某座灯塔的建成年份、记载它的地方志名称及编纂者，不要只记录建成年份而遗漏文献名称与编纂者。

不同来源、不同对象或不能可靠合并的信息分别记录。

每组证据保留：

- doc：材料的文档编号，只填写编号。
- needs：这组材料实际涉及的信息需求。
- object：材料中的实际相关对象。
- note：材料实际表达的信息。
- quotes：支持这些关键信息的原文片段。

needs 应根据整组材料的内容填写，而不是仅根据主要对象填写。

如果一组材料同时包含候选身份、出生地及任职经历，应检查这些内容是否分别对应不同需求，不能遗漏直接相关的需求编号。

无法可靠对应具体需求，但确实具有检索价值的线索，允许 needs 为空。

不要为了填写需求编号而强行建立关联。

忠实保留材料的表达和确定程度，不将推断、可能性或间接关系写成材料直接证明的事实。

不能仅凭一项事实就推导出材料没有明确表达的另一项事实。

原文引用必须覆盖证据概括中的关键事实和关系。特别是重要姓名、书名、时间及实体关系，不能只出现在概括中而没有相应材料依据。

对于程序标记为以前已返回且本次内容省略的文档，不重新提取或推测其内容。

"""

# 3.2  replace the uses paragraphs of section 5;  3.3  add the quote requirement right after them
USES_OLD = """当 Agent 明确复述、引用或依据外部信息时，在 uses 中记录它实际使用的信息及可确定的来源线索。

如果无法确定具体来源，source_hint 留空。

如果无法确定某个认知是否来自外部材料，只记录其实际认知，不强行填写 uses。

不要猜测历史证据编号。
"""
USES_NEW = """当 Agent 明确引用、复述或依据外部材料时，在 uses 中记录它实际使用的信息及可确定的来源线索。

如果 Agent 将先前材料中的人物姓名、机构、书名或其他具体信息作为新的检索对象，也应保留这一信息采用过程。

uses 记录的是 Agent 实际使用了什么信息，不代表该信息已经得到正确理解或可靠验证。

一个完整的认知过程仍然可以作为一条 understanding 记录。

但是，如果该认知过程使用了来自不同材料的相对独立信息，可以在其 uses 列表中分别记录这些采用信息。

例如，Agent 同时使用了某艘船的下水年份、船级登记编号和母港，而这些信息来自不同材料，应分别记录实际使用的信息。

不要将来自不同来源的多项信息强行归给同一篇文档。

source_hint 只记录能够确定的来源，例如 Agent 明确提到的文档、标题或当前材料中能够明确定位的直接引用。

如果只知道 Agent 使用了某项历史信息，却无法确定来自哪篇文档，source_hint 留空。

不要仅根据历史文档标题猜测其中包含什么信息。

不要为了让程序成功匹配而编造文档编号或来源。

如果 Agent 只是表达自己的猜测、知识或推断，并未明确表现出对外部材料的使用，不强行填写 uses。

不评价 Agent 的信息采用是否正确，不进行证据有效性判断。

每条具有实际认知内容的 understanding 记录，都需要至少一个来自对应 T(k) 的原文片段，支持该记录中的核心判断或行动。

如果记录包含重要的认知变化、候选切换、证据采用或反复推演，可以分别保留支持关键变化的多个原文片段。

引用不要求覆盖每一句概括，也不需要复制大段思考。

如果没有任何原文可以支持某个判断，不要补造该判断或引用。

不得从其他生成段、工具返回或最终答案中复制内容，冒充当前 T(k) 的原文。
"""


# user request 2026-12-04: the section-7 example inherited from v4.6 mirrored diagnostic sample 13 -> neutral example,
# same teaching point (two materials disagree on a year; interval computed; reconsidered; original year kept; next plan)
SECTION7 = [
    ("某次返回中，一份材料记载某公司于2008年成立，创始人的女儿于2017年担任艺术总监，且从事摄影工作。另一份材料只记载该公司于2009年开始营业。",
     "某次返回中，一份材料记载某条运河于1868年开凿，主持工程的测量师的侄子于1877年接任河道总管，且擅长绘制地图。另一份材料只记载该运河于1869年开始通航。"),
    ("Agent 在返回后认为2017减2008等于9年，符合题目要求；随后考虑2009年是否才是成立时间，反复核对两份材料后仍采用2008年，并计划查询该创始人的早期经历。",
     "Agent 在返回后认为1877减1868等于9年，符合题目要求；随后考虑1869年是否才是开凿时间，反复核对两份材料后仍采用1868年，并计划查询该测量师的早期经历。"),
    ("- 第一份材料：公司2008年成立，创始人的女儿2017年担任艺术总监，且从事摄影工作。\n- 第二份材料：公司2009年开始营业。",
     "- 第一份材料：运河1868年开凿，主持工程的测量师的侄子1877年接任河道总管，且擅长绘制地图。\n- 第二份材料：运河1869年开始通航。"),
    ("- 根据第一份材料采用2008年和2017年，计算间隔9年，认为符合条件。随后因第二份材料出现2009年而重新考虑成立时间，反复核对后仍采用2008年，并决定进一步查询创始人的早期经历。",
     "- 根据第一份材料采用1868年和1877年，计算间隔9年，认为符合条件。随后因第二份材料出现1869年而重新考虑开凿时间，反复核对后仍采用1868年，并决定进一步查询测量师的早期经历。"),
    ("不要将上述连续过程拆分成“认定2008年”“认定2017年”“计算9年”“怀疑2008年”“再次认定2008年”等大量孤立记录。",
     "不要将上述连续过程拆分成“认定1868年”“认定1877年”“计算9年”“怀疑1868年”“再次认定1868年”等大量孤立记录。"),
    ("也不要省略其重新考虑2009年的过程。", "也不要省略其重新考虑1869年的过程。"),
]

def build():
    with open(os.path.join(HERE, 'PROMPT_V46_SYSTEM.md'), encoding='utf-8') as f:
        s = f.read()
    assert s.count(WHY_ANCHOR) == 1
    s = s.replace(WHY_ANCHOR, WHY_ANCHOR + WHY_ADD)
    a, b = s.index('### 4. evidence：搜索得到了什么'), s.index('### 5. understanding：怎样理解这次返回')
    s = s[:a] + EVIDENCE_NEW + s[b:]
    assert s.count(USES_OLD) == 1
    s = s.replace(USES_OLD, USES_NEW)
    for old, new in SECTION7:
        assert s.count(old) == 1, old[:30]
        s = s.replace(old, new)
    return s


if __name__ == '__main__':
    system = build()
    with open(os.path.join(HERE, 'PROMPT_V47_SYSTEM.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(system)
    with open(os.path.join(HERE, 'PROMPT_NARR_V46.json'), encoding='utf-8') as f:
        v46 = json.load(f)
    with open(os.path.join(HERE, 'PROMPT_V46_SYSTEM.md'), encoding='utf-8') as f:
        assert v46['system'] == f.read(), 'v4.6 copies disagree'
    user = v46['user']                      # unchanged
    obj = {'system': system, 'user': user,
           'revision': 'narr v4.7 (2026-12-04): v4.6 system prompt with spec sections 3.1-3.4 applied verbatim '
                       '(six sample-mirroring examples and the inherited section-7 example replaced by neutral ones; evidence section replaced: value-based selection, empty evidence allowed, retrieval clues, '
                       'needs over the whole group, quotes cover key facts; uses paragraphs replaced: per-source uses, '
                       'reliable source_hint only; one T(k) quote per substantive understanding; plan_quote verbatim only). '
                       'User template and JSON schema unchanged from v4.6.'}
    with open(os.path.join(HERE, 'PROMPT_NARR_V47.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print('system chars', len(system))
