# -*- coding: utf-8 -*-
"""Expected v3-lite chain for new20c_05, hand-written by Claude to show the target format.
Uses the real information needs produced in the narr v3 run (copied, not regenerated)."""
import json, os, shutil
H = os.path.dirname(os.path.abspath(__file__))
SRC_NEEDS = os.path.join(H, '..', '..', 'chain-local-narr3-20261130', 'RAW', 'needs', 'new20c_05.json')

DOC_SENT = ('on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration of Human Rights at the Palais de Chaillot; '
            'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon')
ZOE = 'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon'
K1 = "I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948."
Q2 = 'So the city is Paris, the year is 1948, and the reactor is "Zoé".'
Q3 = "The document snippet confirms that the Universal Declaration of Human Rights was adopted in Paris on December 10, 1948."
Q4 = 'Based on the information, the reactor\'s name is "Zoé".'
P4 = 'Let me verify this information by searching for more details about the "Zoé" reactor.'

R05 = {"steps": [
    {"call": 1,
     "why": "「Let me start by searching for information about the Universal Declaration of Human Rights adoption.」先查宣言在哪里、哪一年通过",
     "targets": [{"need": "A", "target": "宣言通过的城市"}, {"need": "B", "target": "宣言通过的年份"}],
     "evidence": [],
     "understanding": [{"text": "搜索没有返回；agent 明确说是自己知道的，认定巴黎、1948，转去查反应堆", "quote": K1, "needs": ["A", "B"]}]},
    {"call": 2,
     "why": "「Let me search for information about nuclear reactors tested in Paris in 1948.」A、B 已凭自己知道的认定，转查反应堆",
     "targets": [{"need": "C", "target": "1948 年在巴黎测试的第一座核反应堆"}],
     "evidence": [{"doc": "wiki25:8177115", "note": "1948-12-10 联合国大会在巴黎 Palais de Chaillot 通过《世界人权宣言》；1948-12-15 法国第一座核反应堆 Zoé 在 Fort de Châtillon 测试",
                   "quote": DOC_SENT, "needs": ["A", "B", "C"], "discussed": True}],
     "understanding": [{"text": "文档同时给出城市、年份和反应堆，此前凭自己知道的 Paris、1948 得到材料支持；认定 Zoé，但想打开原文确认", "quote": Q2, "needs": ["A", "B", "C"]}]},
    {"call": 3,
     "why": "「Let me verify this by opening the document to confirm the details.」已经认定，想打开原文核对",
     "targets": [{"need": "C", "target": "打开文档 8177115 核对 Zoé 等细节"}],
     "evidence": [{"doc": "wiki25:8177115@0", "note": "只返回开头片段，写到 1948-12-10 通过宣言就被截断，没有反应堆那句",
                   "quote": "on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration", "needs": ["A", "B"], "discussed": True}],
     "understanding": [{"text": "片段支持宣言部分", "quote": Q3, "needs": ["A", "B"]},
                       {"text": "又说片段提到 Zoé 测试：这句不在本次片段里，出自第 2 次调用返回的同一篇文档；准备再搜 Zoé 核实", "quote": "", "needs": ["C"]}]},
    {"call": 4,
     "why": f"「{P4}」要再核实 Zoé",
     "targets": [{"need": "C", "target": "Zoé 反应堆的更多细节（Paris、1948、Fort de Châtillon）"}],
     "evidence": [{"doc": "wiki25:8177115", "note": "1948-12-15 Zoé 在 Fort de Châtillon 测试", "quote": ZOE, "needs": ["C"], "discussed": True}],
     "understanding": [{"text": "新文档都无关；依据再次返回的旧文档（第 2 次调用）认定 Zoé，准备交卷", "quote": Q4, "needs": ["C"]}]}],
    "ending": "agent 交卷 Zoé，最后一段思考说要把它作为答案提交。"}

if __name__ == '__main__':
    os.makedirs(os.path.join(H, 'RAW', 'needs'), exist_ok=True)
    os.makedirs(os.path.join(H, 'RAW', 'narr', 'pass1'), exist_ok=True)
    shutil.copyfile(SRC_NEEDS, os.path.join(H, 'RAW', 'needs', 'new20c_05.json'))
    json.dump({'parsed': R05, 'note': 'hand-written expected chain'},
              open(os.path.join(H, 'RAW', 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('written')
