# -*- coding: utf-8 -*-
"""Offline tests for narr42.py (no model calls). usage: python test_narr42.py <nogold_inputs_dir>"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr42

INPUTS = sys.argv[1]
P = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V42.json'), encoding='utf-8'))
T05 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
T18 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_18.md'), encoding='utf-8').read())
N05 = json.load(open(os.path.join(HERE, 'NEEDS_FROZEN', 'new20c_05.json'), encoding='utf-8'))['parsed']
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


DOC_SENT = ('on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration of Human Rights at the Palais de Chaillot; '
            'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon')
R = {"steps": [
    {"call": 1, "why": "先查宣言通过的城市和年份。", "plan_from": "T0",
     "plan_quote": ["Let me start by searching for information about the Universal Declaration of Human Rights adoption."],
     "targets": [{"need": "A", "target": "宣言通过的城市"}, {"need": "B", "target": "宣言通过的年份"}], "evidence": [],
     "read": "【A/B】搜索没有返回，Agent 自述已知是巴黎、1948 年。",
     "read_quotes": ["I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948."], "repeat": None},
    {"call": 2, "why": "城市和年份已按自述认定，转查 1948 年巴黎测试的反应堆。",
     "plan_quote": ["Let me search for information about nuclear reactors tested in Paris in 1948."],
     "targets": [{"need": "C", "target": "1948 年巴黎测试的第一座反应堆"}],
     "evidence": [{"doc": "wiki25:8177115", "kind": "本次新内容", "note": "1948-12-10 巴黎通过宣言；1948-12-15 Zoé 在 Fort de Châtillon 测试",
                   "quote": DOC_SENT, "needs": ["A", "B", "C"], "discussed": True}],
     "read": "【C】认定反应堆是 Zoé。", "read_quotes": ["So the city is Paris, the year is 1948, and the reactor is \"Zoé\"."], "repeat": None},
    {"call": 3, "why": "打开原文核对。", "plan_quote": ["Let me verify this by opening the document to confirm the details."],
     "targets": [{"need": "C", "target": "打开文档核对"}],
     "evidence": [{"doc": "wiki25:8177115@0", "kind": "本次新内容", "note": "打开后的片段开头讲第四共和国时期巴黎的几件大事",
                   "quote": "Three other events with long-term significance took place in Paris", "needs": ["A"], "discussed": True}],
     "read": "【A/B】认为片段确认了宣言部分。",
     "read_quotes": ["The document snippet confirms that the Universal Declaration of Human Rights was adopted in Paris on December 10, 1948."], "repeat": None},
    {"call": 4, "why": "再核实 Zoé。", "plan_quote": ["Let me verify this information by searching for more details about the \"Zoé\" reactor."],
     "targets": [{"need": "C", "target": "Zoé 的更多细节"}],
     "evidence": [{"doc": "wiki25:8177115", "kind": "旧证据", "from_call": 2, "use": "再次用来确认 Zoé", "note": "Zoé 1948-12-15 测试",
                   "quote": DOC_SENT, "needs": ["C"]}],
     "read": "【C】认定 Zoé。", "read_quotes": [], "repeat": None}],
    "ending": "正式提交 Zoé。",
    "claim_checks": [
        {"call": 2, "claim": "反应堆是 Zoé", "claim_quote": "So the city is Paris, the year is 1948, and the reactor is \"Zoé\".",
         "type": "直接支持", "docs": ["wiki25:8177115"], "basis": "第 2 次调用的文档写了 Zoé 1948-12-15 测试。", "later": ""}]}

m = narr42.narr_messages(P, T05, N05)
eq('system is frozen prompt', m[0]['content'] == P['system'], True)
eq('user carries frozen needs', '信息需求：\n最终要回答：' in m[1]['content'], True)
eq('reading-range lines', m[1]['content'].count('理由看上面的 T'), 4)
eq('opened doc labelled as old', '打开第2次调用返回过的文档' in m[1]['content'], True)
eq('opened doc not called new', 'wiki25:8177115@0 History of Paris (1946–2000)（新文档）' in m[1]['content'], False)
eq('no gold line', any(l.startswith('标准答案') for l in m[1]['content'].splitlines()), False)

eq('feedback none', narr42.feedback(T05, T05['stages'][0]), '本次无返回')
eq('feedback opened', narr42.feedback(T05, T05['stages'][2]), '本次返回 1 篇：新 0 篇，打开旧文档 1 篇（第 2 次调用返回过，本次是打开后的片段）')
eq('feedback old', narr42.feedback(T05, T05['stages'][3]), '本次返回 10 篇：新 9 篇，旧 1 篇（来自第 2 次调用）')
g4 = narr42.render_got(T05, T05['stages'][3], narr42.row_of(R, 4))
eq('old evidence rendered', '旧证据（第 2 次返回的文档 wiki25:8177115）' in g4 and '——再次用来确认 Zoé' in g4, True)
eq('old evidence not counted as cited return', g4.endswith('其余 10 篇未提取'), True)

c = narr42.check(T05, N05, R)
eq('clean chain problems', c['problems'], [])
eq('clean counts', (c['plan_here'], c['read_here'], c['ev_new'], c['ev_old'], c['claims_direct']), (4, 3, 2, 1, 1))

B = copy.deepcopy(R)
B['steps'][0]['read'] = '【A/B】Agent 自述已知是巴黎、1948 年，准备查反应堆。'
B['steps'][0]['why'] = '先查宣言。「Let me start」'
B['steps'][0]['plan_quote'] = ["Let me verify this by opening the document to confirm the details."]      # from T2
B['steps'][1]['evidence'][0]['note'] += '。Gibbs 在 1878 年定义，早于 Boltzmann 1872 年的工作'
B['steps'][1]['evidence'].append({"doc": "wiki25:8177115", "kind": "旧证据", "from_call": 1, "use": "x", "note": "x", "quote": DOC_SENT, "needs": ["C"]})
B['steps'][1]['repeat'] = {"what": "重复列条件", "segs": ["T9"], "new": "无新增"}
B['steps'][2]['evidence'].append({"doc": "wiki25:7904500", "kind": "本次新内容", "note": "x", "quote": "x" * 3, "needs": ["A"], "discussed": False})
B['steps'][3]['evidence'][0]['from_call'] = 3
B['claim_checks'].append({"call": 1, "claim": "宣言在巴黎", "claim_quote": "The document snippet confirms that the Universal Declaration of Human Rights was adopted in Paris on December 10, 1948.",
                          "type": "确定", "docs": ["wiki25:8177115"], "basis": "x"})
b = narr42.check(T05, N05, B)
eq('read plan row', b['read_plan_rows'], 1)
eq('prose bracket quote', b['prose_bracket_quotes'], 1)
eq('plan quote from later thinking', b['plan_future'], 1)
eq('year order', b['year_order'], 1)
eq('old evidence not earlier', b['ev_old_not_earlier'], 1)
eq('old evidence from_call bad', b['ev_old_from_call_bad'], 2)
eq('new evidence not returned here', b['ev_new_not_returned_here'], 1)
eq('repeat segs bad', b['repeat_seg_bad'], 1)
eq('claim flags', (b['claim_type_bad'], b['claim_quote_future'], b['claim_later_material']), (1, 1, 1))

eq('plural acronym not late info', narr42.late_tokens(T18, 2, 'SNDs 在 Kroonstad 的学校背景'), [])
eq('year flag text', narr42.year_order_flags('X 1878 年定义，早于 Y 1872 年的工作') != [], True)
eq('year ok text', narr42.year_order_flags('X 1878 年定义，晚于 Y 1872 年的工作'), [])

with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'RAW')
    os.makedirs(os.path.join(raw, 'needs')); os.makedirs(os.path.join(raw, 'narr', 'pass1'))
    json.dump({'parsed': N05}, open(os.path.join(raw, 'needs', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'parsed': R}, open(os.path.join(raw, 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr42.py'), INPUTS, raw, out, 'new20c_05'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in ('NARR42_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_05.md')), True)
    if r.returncode:
        print(r.stderr[-1500:])
    else:
        md = open(os.path.join(out, 'CHAINS_FOR_CLAUDE', 'new20c_05.md'), encoding='utf-8').read()
        eq('chain has look-up section', '回查区' in md and '“Let me start by searching' in md, True)
        eq('direct-support claim not inline', '｜核查：反应堆是 Zoé' in md, False)

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
