# -*- coding: utf-8 -*-
"""Hand-written trial outputs (Claude acting as the chain model). For format / provenance / ledger tests only,
not evidence of model quality."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ new20c_05
N05 = {"final": "在宣言通过的那座城市、同一年测试的第一座核反应堆叫什么",
       "needs": [{"id": "A", "text": "《世界人权宣言》在哪座城市通过", "question_words": "the city where the Universal Declaration of Human Rights was adopted"},
                 {"id": "B", "text": "宣言通过的年份（反应堆测试与宣言通过发生在同一年）", "question_words": "What was the name of the first nuclear reactor tested in the city where the Universal Declaration of Human Rights was adopted, in the same year?"},
                 {"id": "C", "text": "那一年在该城市测试的第一座核反应堆", "question_words": "the first nuclear reactor tested in the city"}]}
DOC_SENT = ('on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration of Human Rights at the Palais de Chaillot; '
            'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon')
ZOE_SENT = 'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon'
K1 = "I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948."
Q2 = 'So the city is Paris, the year is 1948, and the reactor is "Zoé".'
Q3 = "The document snippet confirms that the Universal Declaration of Human Rights was adopted in Paris on December 10, 1948."
Q4 = 'Based on the information, the reactor\'s name is "Zoé".'
P4 = 'Let me verify this information by searching for more details about the "Zoé" reactor.'
R05 = {"steps": [
    {"call": 1,
     "why": "「Let me start by searching for information about the Universal Declaration of Human Rights adoption.」先查宣言在哪里、哪一年通过",
     "why_plans": ["Let me start by searching for information about the Universal Declaration of Human Rights adoption."],
     "got": "无返回", "facts": [],
     "read": f"搜索没有返回。agent 明确说是自己知道的：「{K1}」据此认定巴黎、1948，准备转去查反应堆",
     "gaps": [{"need": "A", "target": "宣言通过的城市"}, {"need": "B", "target": "宣言通过的年份"}],
     "judgments": [{"need": "A", "status": "已认定 Paris", "quote": K1}, {"need": "B", "status": "已认定 1948", "quote": K1}]},
    {"call": 2,
     "why": "「Let me search for information about nuclear reactors tested in Paris in 1948.」A、B 已凭自己知道的认定，转查反应堆",
     "why_plans": ["Let me search for information about nuclear reactors tested in Paris in 1948."],
     "got": "文档 wiki25:8177115：1948-12-10 联合国大会在巴黎 Palais de Chaillot 通过《世界人权宣言》；1948-12-15 法国第一座核反应堆 Zoé 在 Fort de Châtillon 测试；其余无关",
     "facts": [{"doc": "wiki25:8177115", "quote": DOC_SENT, "needs": ["A", "B", "C"]}],
     "read": f"「{Q2}」文档同时给出城市、年份和反应堆，此前凭自己知道的 Paris、1948 得到材料支持；认定 Zoé，但仍想打开文档确认",
     "gaps": [{"need": "C", "target": "1948 年在巴黎测试的第一座核反应堆"}],
     "judgments": [{"need": "A", "status": "已认定 Paris", "quote": Q2}, {"need": "B", "status": "已认定 1948", "quote": Q2},
                   {"need": "C", "status": "已认定 Zoé", "quote": Q2}]},
    {"call": 3,
     "why": "「Let me verify this by opening the document to confirm the details.」已经认定，想打开原文核对细节",
     "why_plans": ["Let me verify this by opening the document to confirm the details."],
     "got": "文档 wiki25:8177115@0：只返回开头片段，写到 1948-12-10 联合国大会通过《世界人权宣言》就被截断，没有反应堆那句",
     "facts": [{"doc": "wiki25:8177115@0", "quote": "on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration", "needs": ["A", "B"]}],
     "read": f"「{Q3}」片段支持宣言部分。agent 又说片段提到 Zoé 测试：这句不在本次片段里，出自第 2 次调用返回的同一篇文档（8177115）。准备再搜 Zoé 核实",
     "gaps": [{"need": "C", "target": "打开文档 8177115 原文，核对 Zoé 及宣言细节"}],
     "judgments": [{"need": "A", "status": "已认定 Paris", "quote": Q3}, {"need": "B", "status": "已认定 1948", "quote": Q3}]},
    {"call": 4,
     "why": f"「{P4}」要再核实 Zoé",
     "why_plans": [P4],
     "got": "第 2 次调用的旧文档 wiki25:8177115：1948-12-15 Zoé 在 Fort de Châtillon 测试；其余无关（马提尼克政治人物、Air France 等）",
     "facts": [{"doc": "wiki25:8177115", "quote": ZOE_SENT, "needs": ["C"]}],
     "read": f"新文档都无关。agent 依据再次返回的旧文档（第 2 次调用）认定：「{Q4}」准备交卷",
     "gaps": [{"need": "C", "target": "Zoé 反应堆的更多细节（Paris、1948、Fort de Châtillon）"}],
     "judgments": [{"need": "C", "status": "已认定 Zoé", "quote": Q4}]}],
    "ending": "agent 交卷 Zoé。最后一段思考说「I should submit this as the answer.」"}

# ------------------------------------------------------------------ new20c_14
N14 = {"final": "Reed 被封爵的年份与 zither 弦数相加之和",
       "needs": [{"id": "A", "text": "Sir Carol Reed 被封爵的年份", "question_words": "the year Sir Carol Reed, director of \"The Third Man\", was knighted"},
                 {"id": "B", "text": "Anton Karas 为该片配乐所弹、通常与 Viennese tuning 相关的 zither 弦数",
                  "question_words": "the number of strings on a zither typically associated with Viennese tuning, as played by Anton Karas for the film's soundtrack"}]}
P3a = "Let me open the Zither document to see if it mentions Anton Karas specifically or if there's a more specific number associated with him."
P3b = "Let me check if there's a specific document about Anton Karas that mentions the number of strings."
W2 = 'Now I need to find information about the number of strings on a zither typically associated with Viennese tuning, as played by Anton Karas for "The Third Man" soundtrack.'
R14 = {"steps": [
    {"call": 1,
     "why": "「Let me start by searching for information about Carol Reed and his knighthood.」题目要两个数相加，先查封爵年份",
     "why_plans": ["Let me start by searching for information about Carol Reed and his knighthood."],
     "got": "文档 wiki25:425670：1952 年 Reed 成为第二位因电影获封骑士的英国导演；其余无关",
     "facts": [{"doc": "wiki25:425670", "quote": "In 1952, he became only the second British film director to be knighted for his craft.", "needs": ["A"]}],
     "read": "「The search result shows that Carol Reed was knighted in 1952.」认定 1952，准备转查弦数",
     "gaps": [{"need": "A", "target": "Carol Reed 的封爵年份"}],
     "judgments": [{"need": "A", "status": "已认定 1952", "quote": "The search result shows that Carol Reed was knighted in 1952."}]},
    {"call": 2,
     "why": f"「{W2}」A 已认定，转查弦数",
     "why_plans": ["Let me search for information about Anton Karas and the zither."],
     "got": "文档 wiki25:1926760：Karas 在压力下写出 Harry Lime theme，未提弦数；文档 wiki25:425669：Reed 在维也纳偶然发现 zither 演奏者 Karas，未提弦数；其余无关",
     "facts": [{"doc": "wiki25:1926760", "quote": "Under this pressure, Karas wrote his Harry Lime theme.", "needs": ["B"]},
               {"doc": "wiki25:425669", "quote": "Reed by chance discovered Anton Karas, the zither player who became responsible for the film's music", "needs": ["B"]}],
     "read": "「The search results for Anton Karas don't mention the number of strings on the zither he used.」弦数仍没找到，准备换更具体的查法",
     "gaps": [{"need": "B", "target": "Anton Karas 和 zither（弦数，结合 Viennese tuning）"}],
     "judgments": [{"need": "B", "status": "未解决", "quote": "The search results for Anton Karas don't mention the number of strings on the zither he used."}]},
    {"call": 3,
     "why": "「I need to search more specifically for the number of strings on a Viennese zither or the specific instrument Anton Karas played.」换更具体的查法；查询里带上了 35，思考未说明为何选 35",
     "why_plans": ["I need to search more specifically for the number of strings on a Viennese zither or the specific instrument Anton Karas played."],
     "got": "文档 wiki25:482859：concert zither 有 29 到 38 根弦，34 或 35 最常见；其余无关",
     "facts": [{"doc": "wiki25:482859", "quote": "A concert zither may have from 29 to 38 strings, with 34 or 35 being most typical.", "needs": ["B"]}],
     "read": ("先复述 1952（出自第 1 次调用的返回）；读到「The search results also indicate that a concert zither may have from 29 to 38 strings, with 34 or 35 being most typical.」"
              "随后说「This implies I need to find the specific number of strings on the instrument Anton Karas played, which is likely the 35-string zither.」倾向 35，但要确认 Karas 用的具体弦数"),
     "gaps": [{"need": "B", "target": "Anton Karas 的 zither 弦数（带候选 35）"}],
     "judgments": [{"need": "A", "status": "已认定 1952", "quote": "The search results indicate that Carol Reed was knighted in 1952."},
                   {"need": "B", "status": "倾向 35", "quote": "This implies I need to find the specific number of strings on the instrument Anton Karas played, which is likely the 35-string zither."}]},
    {"call": 4,
     "why": f"「{P3a}」后来又说「{P3b}」前一个打算没有撤回，两个都保留；实际打开的是 Anton Karas 那篇",
     "why_plans": [P3a, P3b],
     "got": "文档 wiki25:1926760@0：只返回 Anton Karas 词条开头，没有弦数",
     "facts": [],
     "read": ("「Based on the search result, 35 is the most typical number.」材料（第 3 次调用的文档 482859）并列写了『34 or 35 being most typical』；"
              "agent 随后采用 35，未说明为何在两种规格中选 35；又复核第 1 次调用的 1952，算出 1987，准备交卷"),
     "gaps": [{"need": "B", "target": "打开 Anton Karas 词条找弦数"}],
     "judgments": [{"need": "B", "status": "已认定 35", "quote": "Based on the search result, 35 is the most typical number."},
                   {"need": "A", "status": "已认定 1952", "quote": "From the first search, Carol Reed was knighted in 1952."}]}],
    "ending": "agent 交卷 1987。最后一段思考说「So the answer should be 1952 + 35 = 1987.」弦数 35 是它从材料并列的 34 或 35 中选取的"}

if __name__ == '__main__':
    for sub in ('RAW/needs', 'RAW/narr/pass1'):
        os.makedirs(os.path.join(H, sub), exist_ok=True)
    for t, n, r in (('new20c_05', N05, R05), ('new20c_14', N14, R14)):
        for sub, obj in (('RAW/needs', n), ('RAW/narr/pass1', r)):
            json.dump({'parsed': obj, 'note': 'hand-written trial fixture'},
                      open(os.path.join(H, sub, t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('fixtures written')
