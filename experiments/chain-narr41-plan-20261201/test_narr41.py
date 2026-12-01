# -*- coding: utf-8 -*-
"""Offline tests for narr41.py (no model calls). usage: python test_narr41.py <nogold_inputs_dir>"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr41

INPUTS = sys.argv[1]
P = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V41.json'), encoding='utf-8'))
T05 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
T03 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_03.md'), encoding='utf-8').read())
N05 = json.load(open(os.path.join(HERE, 'NEEDS_FROZEN', 'new20c_05.json'), encoding='utf-8'))['parsed']
N03 = json.load(open(os.path.join(HERE, 'NEEDS_FROZEN', 'new20c_03.json'), encoding='utf-8'))['parsed']
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


DOC_SENT = ('on December 10, 1948, the United Nations General Assembly adopted the Universal Declaration of Human Rights at the Palais de Chaillot; '
            'on December 15, 1948, "Zoé", the first French nuclear reactor, designed by Frédéric Joliot-Curie, was tested at located at Fort de Châtillon')
K1 = "I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948."
R = {"steps": [
    {"call": 1, "why": "先查宣言。「Let me start by searching for information about the Universal Declaration of Human Rights adoption.」",
     "targets": [{"need": "A", "target": "宣言通过的城市"}, {"need": "B", "target": "宣言通过的年份"}], "evidence": [],
     "read": f"【A/B】搜索没有返回，agent 自述已知：「{K1}」"},
    {"call": 2, "why": "转查反应堆。「Let me search for information about nuclear reactors tested in Paris in 1948.」",
     "targets": [{"need": "C", "target": "1948 年巴黎测试的第一座反应堆"}],
     "evidence": [{"doc": "wiki25:8177115", "note": "1948-12-10 巴黎通过宣言；1948-12-15 Zoé 测试", "quote": DOC_SENT, "needs": ["A", "B", "C"], "discussed": True}],
     "read": "【C】认定 Zoé。「So the city is Paris, the year is 1948, and the reactor is \"Zoé\".」"},
    {"call": 3, "why": "核对原文。「Let me verify this by opening the document to confirm the details.」",
     "targets": [{"need": "C", "target": "打开文档核对"}], "evidence": [], "read": "【A/B】片段支持宣言部分。"},
    {"call": 4, "why": "再核实 Zoé。「Let me verify this information by searching for more details about the \"Zoé\" reactor.」",
     "targets": [{"need": "C", "target": "Zoé 的更多细节"}], "evidence": [], "read": "【C】认定 Zoé，准备交卷。"}],
    "ending": "正式提交 Zoé。",
    "claim_checks": [
        {"call": 1, "claim": "宣言在巴黎、1948 年通过", "status": "尚未定位", "basis": "第1次调用无返回；之后第2次调用的文档 wiki25:8177115 才出现相关材料。"},
        {"call": 2, "claim": "反应堆是 Zoé", "status": "已定位", "basis": "第2次调用文档 wiki25:8177115。"}]}

m = narr41.narr_messages(P, T05, N05)
eq('system is frozen prompt', m[0]['content'] == P['system'], True)
eq('user carries frozen needs', '信息需求：\n最终要回答：' in m[1]['content'], True)
eq('user has reading-range lines', m[1]['content'].count('理由看上面的 T'), 4)
eq('no gold line', any(l.startswith('标准答案') for l in m[1]['content'].splitlines()), False)

eq('feedback no return', narr41.feedback(T05, T05['stages'][0]), '本次无返回')
eq('feedback new only', narr41.feedback(T05, T05['stages'][2]), '本次返回 1 篇：新 1 篇')
eq('feedback old docs', '旧 1 篇（来自第 2 次调用）' in narr41.feedback(T05, T05['stages'][3]), True)
eq('got starts with feedback', narr41.render_got(T05, T05['stages'][1], narr41.row_of(R, 2)).startswith('〔本次返回 10 篇'), True)
eq('got unextracted wording', narr41.render_got(T05, T05['stages'][3], narr41.row_of(R, 4)).endswith('未提取（共 10 篇）'), True)

c = narr41.check(T05, N05, R)
eq('clean chain', c['problems'], [])
eq('claims counted', (c['claims'], c['claims_located'], c['claims_unlocated']), (2, 1, 1))
R2 = copy.deepcopy(R)
R2['claim_checks'][0]['status'] = '已定位'                         # uses a call-2 document as basis for a call-1 claim
R2['claim_checks'].append({"call": 9, "claim": "x", "status": "确定", "basis": "文档 wiki25:999999"})
c2 = narr41.check(T05, N05, R2)
eq('later material flagged', c2['claim_later_material'], 1)
eq('bad call and status', (c2['claim_call_bad'], c2['claim_status_bad'], c2['claim_doc_unknown']), (1, 1, 1))

eq('abbreviation not counted as late info', narr41.late_tokens(T03, 1, 'IAU 正式采用分类法的年份'), [])
eq('initials found', 'IAU' in narr41.initials(T03['question']), True)

with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'RAW')
    os.makedirs(os.path.join(raw, 'needs')); os.makedirs(os.path.join(raw, 'narr', 'pass1'))
    json.dump({'parsed': N05}, open(os.path.join(raw, 'needs', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'parsed': R}, open(os.path.join(raw, 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr41.py'), INPUTS, raw, out, 'new20c_05'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in ('NARR41_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_05.md')), True)
    if r.returncode:
        print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
