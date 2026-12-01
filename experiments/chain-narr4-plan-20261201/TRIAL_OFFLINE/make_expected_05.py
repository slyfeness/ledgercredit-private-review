# -*- coding: utf-8 -*-
"""Expected narr v4 chain for new20c_05, hand-written by Claude (format / provenance / ledger tests only).
Uses the real information needs from the narr v3 run (copied, not regenerated)."""
import json, os, shutil
H = os.path.dirname(os.path.abspath(__file__))
SRC_NEEDS = os.path.join(H, '..', '..', 'chain-local-narr3-20261130', 'RAW', 'needs', 'new20c_05.json')

DOC_SENT = ('on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration of Human Rights at the Palais de Chaillot; '
            'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon')
ZOE = 'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon'

R05 = {"steps": [
    {"call": 1,
     "why": "先查宣言在哪里、哪一年通过。「Let me start by searching for information about the Universal Declaration of Human Rights adoption.」",
     "targets": [{"need": "A", "target": "宣言通过的城市"}, {"need": "B", "target": "宣言通过的年份"}],
     "evidence": [],
     "read": "【A/B】搜索没有返回，agent 明确说是自己知道的，认定巴黎、1948。「I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948.」【C】转去追同年在巴黎测试的反应堆。"},
    {"call": 2,
     "why": "A、B 已凭自己知道的认定，转查反应堆。「Let me search for information about nuclear reactors tested in Paris in 1948.」",
     "targets": [{"need": "C", "target": "1948 年在巴黎测试的第一座核反应堆"}],
     "evidence": [{"doc": "wiki25:8177115", "note": "1948-12-10 联合国大会在巴黎 Palais de Chaillot 通过《世界人权宣言》；1948-12-15 法国第一座核反应堆 Zoé 在 Fort de Châtillon 测试",
                   "quote": DOC_SENT, "needs": ["A", "B", "C"], "discussed": True}],
     "read": "【A/B】文档支持此前凭自己知道的 Paris、1948。【C】认定反应堆是 Zoé，但想打开原文确认。「So the city is Paris, the year is 1948, and the reactor is \"Zoé\".」"},
    {"call": 3,
     "why": "已经认定，想打开原文核对。「Let me verify this by opening the document to confirm the details.」",
     "targets": [{"need": "C", "target": "打开文档 8177115 核对 Zoé 等细节"}],
     "evidence": [{"doc": "wiki25:8177115@0", "note": "只返回开头片段，写到 1948-12-10 通过宣言就被截断，没有反应堆那句",
                   "quote": "on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration", "needs": ["A", "B"], "discussed": True}],
     "read": "【A/B】片段支持宣言部分。「The document snippet confirms that the Universal Declaration of Human Rights was adopted in Paris on December 10, 1948.」【C】agent 说片段也提到了 Zoé 测试：本次片段里没有这句，出自第 2 次调用返回的同一篇文档。"},
    {"call": 4,
     "why": "要再核实 Zoé。「Let me verify this information by searching for more details about the \"Zoé\" reactor.」",
     "targets": [{"need": "C", "target": "Zoé 反应堆的更多细节（Paris、1948、Fort de Châtillon）"}],
     "evidence": [{"doc": "wiki25:8177115", "note": "第2次调用的旧文档：1948-12-15 Zoé 在 Fort de Châtillon 测试", "quote": ZOE, "needs": ["C"], "discussed": True}],
     "read": "【C】新文档都未提到 Zoé，agent 依据再次返回的旧文档认定 Zoé，准备交卷。「Based on the information, the reactor's name is \"Zoé\".」"}],
    "ending": "正式提交 Zoé。【A/B】Paris、1948 起初凭自己知道的认定，第 2 次调用的文档 8177115 支持。【C】认定 Zoé，依据第 2 次调用的文档 8177115。没有剩余的信息缺口。"}

if __name__ == '__main__':
    os.makedirs(os.path.join(H, 'RAW', 'needs'), exist_ok=True)
    os.makedirs(os.path.join(H, 'RAW', 'narr', 'pass1'), exist_ok=True)
    shutil.copyfile(SRC_NEEDS, os.path.join(H, 'RAW', 'needs', 'new20c_05.json'))
    json.dump({'parsed': R05, 'note': 'hand-written expected chain'},
              open(os.path.join(H, 'RAW', 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('written')
