# -*- coding: utf-8 -*-
"""Offline tests for narr43.py (no model calls). usage: python test_narr43.py <nogold_inputs_dir>"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr43

INPUTS = sys.argv[1]
P = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V43.json'), encoding='utf-8'))
T05 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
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
     "read_quotes": ["I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948."]},
    {"call": 2, "why": "城市和年份已按自述认定，转查 1948 年巴黎测试的反应堆。",
     "plan_quote": ["Let me search for information about nuclear reactors tested in Paris in 1948."],
     "targets": [{"need": "C", "target": "1948 年巴黎测试的第一座反应堆"}],
     "evidence": [{"doc": "wiki25:8177115", "kind": "本次新内容", "note": "1948 年 12 月 15 日 Zoé 在 Fort de Châtillon 测试",
                   "quote": DOC_SENT, "needs": ["C"], "discussed": True}],
     "read": "【C】认定反应堆是 Zoé。", "read_quotes": ["So the city is Paris, the year is 1948, and the reactor is \"Zoé\"."]},
    {"call": 3, "why": "打开原文核对。", "plan_quote": ["Let me verify this by opening the document to confirm the details."],
     "targets": [{"need": "C", "target": "打开文档核对"}],
     "evidence": [{"doc": "wiki25:8177115@0", "kind": "本次新内容", "note": "打开后的片段开头讲第四共和国时期巴黎的几件大事",
                   "quote": "Three other events with long-term significance took place in Paris", "needs": ["A"], "discussed": True}],
     "read": "【A/B】认为片段确认了宣言部分。",
     "read_quotes": ["The document snippet confirms that the Universal Declaration of Human Rights was adopted in Paris on December 10, 1948."]},
    {"call": 4, "why": "再核实 Zoé。", "plan_quote": ["Let me verify this information by searching for more details about the \"Zoé\" reactor."],
     "targets": [{"need": "C", "target": "Zoé 的更多细节"}],
     "evidence": [{"doc": "wiki25:8177115", "kind": "旧证据", "from_call": 2, "use_seg": "T4", "use": "再次用来确认 Zoé", "note": "Zoé 1948-12-15 测试",
                   "quote": DOC_SENT, "needs": ["C"]}],
     "read": "【C】认定 Zoé，准备交卷。", "read_quotes": ["Based on the information, the reactor's name is \"Zoé\"."]}],
    "ending": "正式提交 Zoé。",
    "leads": [{"item": "Zoé", "status": "部分利用", "where": "第 2 次返回，T2 采用"}],
    "claim_checks": [
        {"call": 2, "claim": "反应堆是 Zoé", "claim_quote": "So the city is Paris, the year is 1948, and the reactor is \"Zoé\".",
         "type": "直接支持", "docs": ["wiki25:8177115"], "basis": "第 2 次调用的文档写了 Zoé 1948-12-15 测试。", "later": ""},
        {"call": 1, "claim": "宣言在巴黎通过", "claim_quote": "I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948.",
         "type": "无法定位", "docs": [], "basis": "第 1 次调用没有返回。", "later": "第 2 次调用才出现相关材料。"}]}

# prompt and messages
m = narr43.narr_messages(P, T05, N05)
eq('system is frozen prompt', m[0]['content'] == P['system'], True)
eq('opened doc labelled as old', '打开第2次调用返回过的文档' in m[1]['content'], True)
eq('prompt has no repeat field', '"repeat"' in P['system'], False)
eq('prompt has leads and use_seg', '"leads"' in P['system'] and 'use_seg' in P['system'], True)

# document id normalisation
eq('leading id', narr43.fix_doc(T05, 2, 'wiki25:8177115 History of Paris (1946–2000)'), ('wiki25:8177115', 'leading_id'))
eq('title only', narr43.fix_doc(T05, 2, 'History of Paris (1946–2000)'), ('wiki25:8177115', 'title'))
eq('unknown title', narr43.fix_doc(T05, 2, 'No such title')[1], 'unknown')
eq('id unchanged', narr43.fix_doc(T05, 2, 'wiki25:8177115'), ('wiki25:8177115', 'same'))

# clean chain
c = narr43.check(T05, N05, R)
eq('clean problems', c['problems'], [])
eq('claim kinds', (c['claims_unlocatable'], c['claim_type_bad43']), (1, 0))

# flags
B = copy.deepcopy(R)
B['steps'][0]['read'] = '【A/B】Agent 自述已知是巴黎、1948 年，并注意到 Joliot-Curie。'           # name only in later thinking / material
B['steps'][3]['evidence'][0]['use_seg'] = 'T1'                                               # wrong segment
B['steps'][2]['read_quotes'] = []                                                            # judgment without quote
B['leads'] = [{"item": "Joliot-Curie 设计者线索", "status": "始终未处理", "where": "第 2 次返回"},
              {"item": "x", "status": "不清楚", "where": ""}]
B['ending'] = '调用次数用完，未交卷。'
B['claim_checks'][1]['type'] = '没找到支持'                                                    # v4.2 value, illegal now
b = narr43.check(T05, N05, B)
eq('read name not in thinking', b['read_names_not_in_thinking'], 1)
eq('old use_seg bad', b['old_use_seg_bad'], 1)
eq('judgment without quote', b['read_judgment_without_quote'], 1)
eq('lead untouched but discussed', b['lead_untouched_but_discussed'], 1)
eq('lead status bad', b['lead_status_bad'], 1)
eq('termination wording', b['termination_wording'], 1)
eq('claim type bad', b['claim_type_bad43'], 1)

T2 = copy.deepcopy(T05)
T2['stages'][1]['query'] = 'first nuclear reactor tested Paris 1948 Saclay'
W = copy.deepcopy(R)
W['steps'][1]['why'] = '转查 1948 年 Saclay 测试的反应堆。'
eq('why borrowed from query', narr43.check(T2, N05, W)['why_borrowed_from_query'], 1)
eq('word match not substring', narr43.present('Rain', 'training the model'), False)
eq('abbreviation of earlier name ignored', narr43.names('SND 的学校', 'Sisters of Notre Dame arrived'), set())

# normalised view through check
N = copy.deepcopy(R)
N['steps'][1]['evidence'][0]['doc'] = 'wiki25:8177115 History of Paris (1946–2000)'
n_raw = narr43.check(T05, N05, N)
norm, mp = narr43.normalize_docs(T05, N)
n_norm = narr43.check(T05, N05, norm, mp)
eq('raw view flags unknown doc', n_raw['ev_unknown_doc'], 1)
eq('normalised view clean', (n_norm['ev_unknown_doc'], n_norm['doc_ids_normalised']), (0, 1))

with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'RAW')
    os.makedirs(os.path.join(raw, 'needs')); os.makedirs(os.path.join(raw, 'narr', 'pass1'))
    json.dump({'parsed': N05}, open(os.path.join(raw, 'needs', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'parsed': N}, open(os.path.join(raw, 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr43.py'), INPUTS, raw, out, 'new20c_05'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in
                          ('NARR43_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_05.md', 'NORMALISED/pass1/new20c_05.json')), True)
    if r.returncode:
        print(r.stderr[-1500:])
    else:
        md = open(os.path.join(out, 'CHAINS_FOR_CLAUDE', 'new20c_05.md'), encoding='utf-8').read()
        eq('chain shows leads', '**线索与目标**' in md and 'Zoé · 部分利用' in md, True)
        eq('old evidence shows use_seg', 'T4 使用' in md, True)

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
